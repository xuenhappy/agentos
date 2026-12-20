from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from pathlib import Path
import tempfile
import unittest
from one_writer import Proposal, commit, connect, run, takeover


class OneWriter(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.path = Path(self.t.name) / "a.db"
        self.db = connect(self.path)
        self.addCleanup(self.db.close)
        self.a = Proposal("A", "a", 7, "upper")

    def test_run(self):
        self.assertEqual(run(), ([("accepted", 8), ("stale", 8), ("repeat", 8), ("accepted", 9)],
                                 [("a", "pending"), ("c", "pending")]))

    def test_content_change_or_takeover(self):
        commit(self.db, 1, self.a)
        with self.assertRaises(ValueError):
            commit(self.db, 1, Proposal("A", "a", 7, "lower"))
        self.assertEqual(takeover(self.db, 1), 2)
        with self.assertRaises(PermissionError):
            commit(self.db, 1, self.a)
        with self.assertRaises(PermissionError):
            takeover(self.db, 1)
        with self.assertRaises(PermissionError):
            commit(self.db, 2, Proposal("B", "b", 8, "upper"))

    def test_rollback(self):
        with self.assertRaises(RuntimeError):
            commit(self.db, 1, self.a, fail=True)
        self.assertEqual(self.db.execute("SELECT version FROM head").fetchone(), (7,))
        for relation in ("event", "outbox"):
            self.assertEqual(self.db.execute("SELECT * FROM "+relation).fetchall(), [])
        self.assertEqual(commit(self.db, 1, self.a), ("accepted", 8))

    def test_parallel(self):
        barrier = Barrier(2, timeout=5)
        def submit(p):
            db = connect(self.path)
            try:
                barrier.wait()
                return commit(db, 1, p)
            finally:
                db.close()
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(submit, [self.a, Proposal("A", "b", 7, "lower")]))
        self.assertCountEqual(results, [("accepted", 8), ("stale", 8)])
        self.assertEqual(self.db.execute("SELECT count(*) FROM outbox").fetchone()[0], 1)
