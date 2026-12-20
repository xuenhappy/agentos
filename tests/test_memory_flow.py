import unittest
from math import exp

from memory_flow import Leak, ROWS, TAUS, compare, trajectory


class MemoryFlowTest(unittest.TestCase):
    def test_matches_kernel(self):
        events = []
        for k, x, ref, out in compare():
            for a, b in zip(x, ref):
                self.assertAlmostEqual(a, b, places=14)
            if "report" in out:
                events.append(k)
        self.assertEqual(events, [4, 8, 12, 16])

    def test_step_and_bound(self):
        model = Leak(ROWS, TAUS, (1., 0., 0., 0.))
        self.assertAlmostEqual(model.bound(1), .4+.6*exp(-1/64))
        for _, x, gap, limit in trajectory(128):
            self.assertLessEqual(max(map(abs, x)), 1.)
            self.assertLessEqual(gap, limit + 1e-14)
        self.assertEqual(model.bound(0), 1.)
        self.assertEqual(model.step(0, (1., 0., 0., 0.)), (1., 0., 0., 0.))

    def test_failure_does_not_publish_partial_step(self):
        model = Leak(ROWS, TAUS, (1., 0., 0., 0.))
        original = model.state
        for dt, u in ((-.1, (0.,)*4), (1, (0.,)), (1, (0.,)*3 + (float("nan"),))):
            with self.assertRaises(ValueError):
                model.step(dt, u)
            self.assertEqual(model.state, original)
        for edge, t in ((1, 2), (0, 0)):
            with self.assertRaises(ValueError):
                Leak([[(edge, .4)]], [t], [0.])
