from group_memory import episodes,Report,cascade,traffic
from dataclasses import replace
from itertools import permutations
import unittest


class GroupTest(unittest.TestCase):
    def test_join(self):
        reports=(Report("g",8,"A","gap",1),Report("g",8,"B","join",3),
                 Report("g",8,"C","verified",5))
        a,b,c=reports
        for order in permutations(reports):
            self.assertEqual(episodes((*order,a),"ABC")[("g",8)],("complete",4))
        for extra,status in (((replace(c,share=False),),"unknown"),
                             ((replace(c,source="B"),),"review"),
                             ((c,replace(c,time=6)),"conflict")):
            self.assertEqual(episodes((a,b,*extra),"ABC")[("g",8)][0],status)

    def test_filter(self):
        states=list(cascade([1.]*3+[0.]*27))
        self.assertTrue(all(0<=v<=1 for x in states for v in x))
        self.assertGreater(states[4][2],states[2][2])
        with self.assertRaises(ValueError):
            list(cascade([1],taus=(1,0,10)))

    def test_groups(self):
        self.assertEqual(traffic([5]*4,2,1),(760,160,12))
        self.assertEqual(traffic([20],2,1),(760,760,0))
