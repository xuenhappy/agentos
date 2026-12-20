import math
from contextlib import closing
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from calendar_replay import Ledger, calendar, replay, source


class Protocol(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name)/"lab.db"
        self.log = Ledger(self.file)
        self.addCleanup(self.log.close)

    def first_month(self):
        for day in range(1,32):
            self.log.ingest(day)
        self.assertEqual(self.log.publish(self.log.propose(31)),"accepted")
        self.assertEqual(self.log.head()[3:5],(14/16,1/15))

    def test_dates_and_counts(self):
        self.assertEqual([calendar(x) for x in (31,38,45,59,70,90)],
            ["2025-01-31","2025-02-07","2025-02-14","2025-02-28","2025-03-11","2025-03-31"])
        with self.assertRaises(ValueError):
            source(91)
        self.first_month()
        rows=tuple(self.log.rows(31))
        self.assertEqual([e.eid for e in rows if e.role=="test"],[7,14,21,28])
        self.assertEqual(self.log.db.execute("SELECT count(*) FROM support").fetchone()[0],31)

    def test_incomplete_admission(self):
        with self.assertRaises(RuntimeError):
            self.log.ingest(1,stop_after_fact=True)
        self.assertEqual(self.log.cut(),0)
        self.assertEqual(self.log.recall("wet",1),[])
        self.assertEqual(self.log.ingest(1),1)
        self.assertEqual(self.log.ingest(1),1)
        self.assertEqual(self.log.cut(),1)
        self.assertEqual(self.log.publish(self.log.propose(1)),"insufficient")
        self.assertEqual(self.log.head()[0],0)

    def test_revoke_and_stale(self):
        self.first_month()
        draft=self.log.propose(45)
        self.assertTrue(self.log.revoke(9,45,"withdrawn"))
        self.assertEqual(self.log.head()[3:6],(.5,.5,"fallback"))
        self.assertEqual(self.log.publish(draft),"stale")
        self.assertEqual(self.log.ingest(9),9)
        self.assertFalse(self.log.revoke(9,45,"withdrawn"))
        with self.assertRaises(ValueError):
            self.log.revoke(9,45,"different")
        self.assertEqual(self.log.cut(),32)
        self.assertNotIn(9,[x.eid for x in self.log.rows(32)])
        self.assertIn(9,[x.eid for x in self.log.rows(31)])
        self.assertEqual(self.log.publish(self.log.propose(45)),"accepted")
        self.assertEqual(self.log.head()[3:5],(14/15,1/15))

    def test_withdrawal_atomic(self):
        self.first_month()
        def stop():
            raise RuntimeError("withdrawal interrupted")
        with self.assertRaises(RuntimeError):
            self.log.revoke(9,45,"withdrawn",hook=stop)
        self.assertEqual((self.log.head()[0],self.log.cut()),(1,31))
        self.assertTrue(self.log.revoke(7,45,"held-out source withdrawn"))
        self.assertEqual(self.log.head()[-1],"fallback")

    def test_old_recall_and_slots(self):
        self.first_month()
        hits=self.log.recall("wet",39,cut=9)
        self.assertEqual(hits[0],(.5,9))
        self.assertEqual([i for m,i in hits],[9,7,5,3])
        self.assertAlmostEqual(self.log.recall("wet",69,cut=9)[0][0],.25)
        with self.assertRaises(ValueError):
            self.log.recall("wet",30)
        with self.assertRaises(ValueError):
            self.log.recall("wet",45,slots=5)
        with self.assertRaises(ValueError):
            self.log.recall("wet",45,cut=50)

    def test_bad_candidate(self):
        self.first_month()
        p=self.log.propose(31)
        self.assertEqual(self.log.publish(replace(p,rows=p.rows[:-1])),"lineage+risk")
        self.assertEqual(self.log.publish(replace(p,values=(.98,.02))),"lineage")
        with self.assertRaises(ValueError):
            self.log.publish(replace(p,values=(math.nan,.9)))
        self.assertEqual(self.log.head()[0],1)

    def test_long_replay(self):
        self.log.close()
        r=replay(self.file)
        self.assertEqual(r["integrity"],"ok")
        self.assertEqual(r["counts"],[90,91,6,222,5])
        self.assertEqual(r["events"],[[38,"crash",1,1,38],[45,"revoked",9,2,"stale"]])
        self.assertEqual([x[1] for x in r["snapshots"]],[31,44,58,89])
        self.assertEqual(r["distortion"]["decision"],"lineage+risk")
        self.assertAlmostEqual(r["distortion"]["test"][0],(30/31)**2)
        self.assertAlmostEqual(r["distortion"]["training"][0],(1/31)**2)
        self.assertEqual(r["versions"][-1][3:5],(39/40,1/41))
        self.assertEqual([p[1] for p in r["prequential"]].count(4),31)
        other=replay(self.file.parent/"no_interruption.db",False)
        for field in ("prequential","versions","counts","snapshots","distortion"):
            self.assertEqual(other[field],r[field])
        with closing(Ledger(self.file)) as opened:
            self.assertEqual(opened.db.execute(
               "SELECT v FROM support WHERE eid=9").fetchall(),[(1,)])
            self.assertEqual(len(tuple(opened.rows(91))),89)
            self.assertEqual(len(tuple(opened.rows(45))),45)
            self.assertEqual(len(tuple(opened.rows(46))),44)
            self.assertEqual(opened.db.execute(
               "SELECT count(*) FROM event WHERE id=9").fetchone()[0],1)
