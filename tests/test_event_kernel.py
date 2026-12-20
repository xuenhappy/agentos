import tempfile
from pathlib import Path
import unittest
from event_kernel import Kernel


class Journal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        file = Path(tmp.name) / "state.db"
        self.a, self.b = Kernel(file), Kernel(file)
        for k in (self.a, self.b):
            self.addCleanup(k.db.close)

    def test_abort(self):
        with self.assertRaises(InterruptedError):
            self.a.apply("x", 0, "request", "q", allowed=True, interrupt=True)
        self.assertEqual(self.b.snapshot(), (0, "open", None))
        self.assertEqual(self.b.recovery(), [])
        self.assertEqual(self.b.db.execute("select count(*) from journal").fetchone(), (0,))

    def test_competing(self):
        v = self.b.snapshot()[0]
        self.assertEqual(self.a.apply("x", v, "request", "q", allowed=True), "committed")
        self.assertEqual(self.b.apply("y", v, "request", "s", allowed=True), "stale")
        self.assertEqual(self.a.recovery(), [("q",)])
        with self.assertRaises(ValueError):
            self.a.apply("x", v, "request", "different", allowed=True)

    def test_effect(self):
        self.assertEqual(self.a.apply("r", 0, "request", "q"), "refused")
        self.a.apply("r", 0, "request", "q", allowed=True)
        self.assertEqual(self.a.apply("t", 1, "confirm", "q"), "unverified")
        self.assertEqual(self.a.apply("t", 1, "confirm", "x", observed=True), "unverified")
        self.assertEqual(self.a.apply("t", 1, "confirm", "q", observed=True), "committed")
        self.assertEqual(self.b.apply("t", 1, "confirm", "q", observed=True), "duplicate")
        self.assertEqual(self.b.snapshot(), (2, "closed", None))
