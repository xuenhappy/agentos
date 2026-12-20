import math,unittest
import organization as o

class Organization(unittest.TestCase):
    def test_rank_reversal(self):
        two,four=o.demo()['ranking']
        self.assertEqual(two['C'],.5)
        self.assertLess(two['squares'],four['squares'])
        self.assertGreater(two['C'],four['C'])
    def test_controls(self):
        c,d=o.demo()['measures']
        self.assertEqual(c['activity']['C'],0)
        self.assertAlmostEqual(c['impact']['C'],.576208,places=6)
        self.assertAlmostEqual(c['C'],.4322,places=4)
        self.assertAlmostEqual(d['C'],.1441,places=4)
    def test_missing_and_single(self):
        for row in [[0,0],[1]]:self.assertIsNone(o.distribution(row)['C'])
        with self.assertRaises(ValueError):o.concentration({'a':4},{'b':3},.5)
        self.assertIsNone(o.concentration({'a':1,'b':1},{'a':0,'b':0},.4)['C'])
        for v in [-1,math.nan,math.inf]:
            with self.assertRaises(ValueError):o.distribution([1,v])
    def test_scale(self):
        values=o.demo()
        self.assertEqual(values['change']['common'],3)
        self.assertEqual(values['change']['D'],.4)
        self.assertAlmostEqual(values['plasticity']['per_week'],.072)
        self.assertAlmostEqual(values['plasticity']['normalized'],.288)
        self.assertAlmostEqual(o.plasticity(.4,14,.25/7,(12,16),(4,16),(9,10),.8)['normalized'],.288)
    def test_veto_or_no_control(self):
        self.assertIsNone(o.plasticity(.4,2,.25,(12,16),(0,0),(9,10),.8)['normalized'])
        self.assertEqual(o.plasticity(.4,2,.25,(12,16),(4,16),(9,10),.8,False)['normalized'],0)
        for p in [(5,2),(-1,3),(0,-1)]:
            with self.assertRaises(ValueError):o.ratio(p)
    def test_no_common_edges(self):
        v=set('ab')
        old=(v,{('a','b'):.7},set())
        new=(v,{('b','a'):.3},set())
        r=o.difference(old,new,[.25]*4)
        self.assertEqual((r['common'],r['D']),(0,.25))
        self.assertEqual(o.delta(set(),set()),0)
    def test_hysteresis(self):
        self.assertEqual(o.demo()['edits'],[(3,True),(8,False)])
        self.assertEqual(list(o.approvals([.8,.8,None,.8,.8])),[])
        self.assertEqual(list(o.approvals([.8,.8,.8,.3,.3])),[(3,True),(5,False)])
