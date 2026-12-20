import unittest
from signal_credit import Report, classify, learn, replay, run


class SignalCredit(unittest.TestCase):
    def test_effects(self):
        r = run()
        self.assertEqual(r["queue_only"]["tail"], {"00":5, "01":1, "10":2, "11":0})
        self.assertEqual((r["queue_only"]["shrink"], r["queue_only"]["offload"]), (2,3))
        self.assertEqual((r["with_costs"]["shrink"], r["with_costs"]["offload"]), (-.5,2))
        self.assertEqual((r["external"]["shrink"], r["external"]["offload"]), (0,0))
        self.assertEqual(r["writes"], ["applied", "repeat"])
        self.assertEqual(r["weights"], {"version":7, "shrink":-.05, "offload":.2})

    def test_decomposition(self):
        for q in range(20):
            for a in range(4):
                for capacity in range(12):
                    r = replay(q,a,capacity,2.5,1)
                    self.assertEqual(r["shrink"]+r["offload"], r["total"])

    def test_expiry(self):
        p = Report("e", 10,11,12,7,8)
        self.assertEqual(classify(p,11,7), "current")
        self.assertEqual(classify(p,12,7), "evidence")
        self.assertEqual(classify(p,11,8), "evidence")
        with self.assertRaises(ValueError):
            classify(p,10,7)
        with self.assertRaises(PermissionError):
            classify(Report("e",10,11,12,7,8,"planner"),11,7)

    def test_mismatch(self):
        w = dict(version=1, shrink=0, offload=0)
        seen = {}
        self.assertEqual(learn(w, seen, "e", 2, replay()), "review")
        self.assertFalse(seen)
        learn(w, seen, "e", 1, replay())
        with self.assertRaises(ValueError):
            learn(w, seen, "e", 1, replay(loss=1.5))
        with self.assertRaises(ValueError):
            replay(loss=float("nan"))
