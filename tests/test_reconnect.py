from reconnect import audit,measures,trace,Fact,SCHEDULES
from itertools import permutations
from math import log
import unittest


class RecoverTest(unittest.TestCase):
    def test_overlap(self):
        for log,result in zip(SCHEDULES,[(3,0,0,7),(0,4,4,14),(1,1,1,10)]):
            for xs in permutations(log):
                self.assertEqual(audit([xs,log],10),((),result))
        many=[Fact(str(i),n,1,4) for i,n in enumerate("ABCA",1)]
        self.assertEqual(audit([many],5),((),(2,3,6,9)))

    def test_conflict(self):
        self.assertEqual(audit([SCHEDULES[0],SCHEDULES[1]],10),(("a","b"),None))
        self.assertEqual(audit([],5),((),(5,0,0,0)))
        with self.assertRaises(ValueError):
            audit([[Fact("a","A",1,1)]],5)

    def test_metrics(self):
        x=measures(dict(zip("ABCD",[(1,0)]*2+[(-1,0)]*2)),["AB","CD"],dict(zip("ABCD","xxyy")))
        self.assertEqual(x,(0,.5,log(2)))
        self.assertIsNone(measures({"A":(0,0)},[],{"A":"x"})[0])

    def test_trace(self):
        self.assertAlmostEqual(trace({"a":(0,1),"b":(4,1)},log(2)/4,8),.75)
        with self.assertRaises(ValueError):
            trace({"a":(9,1)},1,8)
