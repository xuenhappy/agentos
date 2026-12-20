from itertools import product
import unittest
from relation_log import replay, Request, Receipt, demo, debt, JOBS, schedule

class LedgerTests(unittest.TestCase):
    def test_grades(self):
        report = demo()
        self.assertEqual((report["tenths"],report["timely"]), (43,16))
        rows = report["slots"]
        self.assertEqual([r["debt"] for r in rows],[5,1,1])
        self.assertEqual((rows[0]["rejected"],rows[2]["duplicate"]), (1,1))
    def test_first(self):
        self.assertEqual(replay([Request("x",0,0,1)],
                         [Receipt("x",0,8),Receipt("x",0,10)],1)[0]["tenths"],8)
    def test_clock(self):
        for x in [Receipt("x",0,8),Receipt("x",2,8),Receipt("y",1,9),Receipt("x",1,11)]:
            with self.assertRaises(ValueError):
                replay([Request("x",1,1,1)],[x],2)
    def test_debt(self):
        self.assertEqual(demo()["burst"],[6,4,2,0,0])
        self.assertEqual(demo()["flat"],[0]*5)
        for a in product(range(4),repeat=4):
            for s in product(range(3),repeat=4):
                expected = max(sum(a[i:])-sum(s[i:]) for i in range(5))
                self.assertEqual(debt(a,s)[-1],expected)
    def test_optimum(self):
        for budget in product(range(7),repeat=3):
            valid=[]
            for mask in product([0,1],repeat=4):
                if not mask[0]: continue
                jobs=[j for j,x in zip(JOBS,mask) if x]
                if all(sum(j.cost[i] for j in jobs)<=b for i,b in enumerate(budget)):
                    valid.append(sum(j.value for j in jobs))
            result = schedule(JOBS,budget)
            self.assertEqual(None if result is None else result[0],max(valid,default=None))
    def test_joint(self):
        report=demo()
        self.assertEqual(report["best"],report["broader"])
        self.assertEqual(report["best"][0],12)
        self.assertNotIn((5,5), report["shared_feasible"])
        self.assertIn((5,1), report["shared_feasible"])
    def test_bad(self):
        a = Request("x",0,1,1)
        with self.assertRaises(ValueError): replay([a,a],[],2)
        with self.assertRaises(ValueError): replay([a],[],0)
        with self.assertRaises(ValueError): debt([1],[])
        with self.assertRaises(ValueError): debt([-1],[0])

