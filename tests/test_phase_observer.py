import unittest
from math import exp
from phase_observer import distance, crossing, graph_metrics, filter_path, run


class PhaseTests(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(distance(set(), set()))
        self.assertIsNone(graph_metrics([set(),set()],1))
        self.assertIsNone(crossing([2,2,2]))
        with self.assertRaises(ValueError):
            crossing([0,1],0)
        with self.assertRaises(ValueError):
            filter_path([1],-1)

    def test_graphs(self):
        r = run()
        for w, num in [(1,63),(4,15),(16,3)]:
            self.assertAlmostEqual(r["graphs"][w]["speed"],num*2/189)
        self.assertEqual(distance({"a","b"},{"b","c"}),2/3)
        self.assertEqual(crossing([0,1]*10),1)

    def test_pulse(self):
        for tau,(end,tail) in run()["pulse"].items():
            self.assertAlmostEqual(end,1-exp(-4/tau))
            self.assertAlmostEqual(tail,end*exp(-12/tau))
            self.assertAlmostEqual(end,filter_path([1]*8,tau,.5)[-1])
