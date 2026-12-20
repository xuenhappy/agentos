from fractions import Fraction as F
from graphlib import CycleError
from pathlib import Path
import json,unittest
from timing import (run, cross_edges,finish_times,mincut,route_budget,
                    placement,inspection,retries,best_window,risk)

class Timings(unittest.TestCase):
    def test_release_and_predecessor(self):
        self.assertEqual([inspection(d)['world'] for d in (12,1,0)],[71,67,67])
        self.assertEqual(finish_times({'a':(2,0,()),'b':(1,8,('a',))})['b'],9)
        with self.assertRaises(CycleError):
            finish_times({'a':(0,0,('b',)),'b':(1,0,('a',))})
        with self.assertRaises(ValueError):
            finish_times({'a':(0,0,('b',))})
    def test_cut(self):
        self.assertEqual(mincut({('s','t'):3,('t','s'):8},'s','t')[0],3)
        self.assertEqual(mincut({('s','a'):9,('t','s'):8},'s','t')[0],0)
        self.assertEqual(run()['minimum_cut']['capacity'],5)
        self.assertEqual(run()['boundary'],[['rp','pr'],[]])
        self.assertEqual(placement(),{'AB':1,'AC':16,'AD':17})
    def test_deadlines(self):
        self.assertEqual([x['feasible'] for x in run()['payload']],[False,True,False])
        self.assertEqual([x['finish_ms'] for x in run()['payload']],[34,26,32])
        self.assertTrue(route_budget(100000,5000,30,10)['feasible'])
        self.assertFalse(route_budget(100001,5000,30,10)['feasible'])
        self.assertIsNone(route_budget(4500,5000,10,10)['load'])
        with self.assertRaises(ValueError):
            route_budget(0,0,10,10)
    def test_exact_retries(self):
        self.assertEqual(retries(160,F(4,5)),(200,1))
        self.assertEqual(retries(100,F(2,5)),(250,1))
        self.assertEqual(retries(1,0),(None,0))
        self.assertEqual(retries(1,0,7),(7,0))
        self.assertEqual(retries(1,1,0),(0,0))
        self.assertEqual(retries(10,F(1,2),3),(F(35,2),F(7,8)))
    def test_slow_window(self):
        self.assertEqual(best_window(50),2)
        self.assertEqual([risk(i) for i in range(1,5)],[4,F(9,4),F(7,3),F(13,4)])
    def test_laplacian(self):
        for vec,lam in [([1,1,1],0),([1,0,-1],1),([1,-2,1],3)]:
            lap=[[1,-1,0],[-1,2,-1],[0,-1,1]]
            self.assertEqual([sum(x*y for x,y in zip(row,vec)) for row in lap],[v*lam for v in vec])
    def test_frozen(self):
        self.assertEqual(run(),json.loads((Path(__file__).resolve().parents[1]/'examples/timing.json').read_text()))
