import json
import random
from pathlib import Path
import unittest

import wm_capacity as m


class CapacityTests(unittest.TestCase):
    def test_probe(self):
        p = m.demo()
        self.assertEqual(p["probe"]["chain"]["dirty"], 3)
        self.assertFalse(p["probe"]["chain"]["excess"])
        self.assertEqual(p["probe"]["star"]["excess"], ["transfer", "updates"])
        self.assertEqual(p["probe"]["dense"]["excess"], list(m.FIELDS))
        self.assertEqual(p["all_dirty_limits"], [30, 17])

    def test_cycle_and_invalid(self):
        arcs = [(0,1), (1,2), (2,0)]
        self.assertEqual(m.affected(3, arcs, [0,0], 100), (3, {0,1,2}))
        self.assertEqual(m.affected(3, arcs, [1], 0), (3, {1}))
        for bad in ([(1,1)], [(0,3)], arcs*2, [(False,1)]):
            with self.assertRaises(ValueError):
                m.affected(3, bad, [0], 0)
        with self.assertRaises(ValueError):
            m.Window((1,)*5, (2,)*5)

    def test_exhaustive_small_graphs(self):
        edges = [(i,j) for i in range(3) for j in range(3) if i != j]
        for bitset in range(1 << len(edges)):
            arcs = [edge for k,edge in enumerate(edges) if (bitset >> k)&1]
            for root in range(3):
                reach = {root}
                for steps in range(5):
                    self.assertEqual(m.affected(3, arcs, [root], steps)[1], reach)
                    reach |= {v for u,v in arcs if u in reach}

    def test_curve_by_enumeration(self):
        rng = random.Random(39)
        for _ in range(40):
            w = m.Window(tuple(rng.randrange(400) for _ in range(5)), (0,)*5)
            for dense in (False,True):
                truth = 0
                for n in range(30):
                    arcs = [(i,j) for i in range(n) for j in range(i+1,n)
                            if dense or i+1 == j]
                    if not m.assess(w,n,arcs,range(n),0)["excess"]:
                        truth = n
                self.assertEqual(truth, m.balanced_bound(w,29,dense))

    def test_quality(self):
        self.assertEqual(m.coherence([], [1,.8,1,1], True), .8)
        self.assertEqual(m.coherence([], [1,None,1,1], False), 0)
        self.assertIsNone(m.coherence([], [1,None,1,1], True))
        with self.assertRaises(ValueError):
            m.coherence([], [1,float("nan"),1,1],True)

    def test_record(self):
        path = Path(__file__).resolve().parents[1]/"examples"/"wm_capacity.json"
        self.assertEqual(m.demo(), json.loads(path.read_text()))
