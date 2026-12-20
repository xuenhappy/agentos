import itertools
import unittest
from fractions import Fraction
from fwlt_budget import frontier, scale, serve


class BudgetChecks(unittest.TestCase):
    def test_frontier(self):
        rows = [(2, 8), (4, 4), (8, 2), (5, 6)]
        self.assertEqual(frontier(rows + rows), rows[:3])
        self.assertEqual(frontier(rows + [(3, 3)]), [(2, 8), (3, 3), (8, 2)])
        self.assertEqual(scale(rows, (3, 3), {0}), Fraction(8, 3))
        self.assertEqual(scale(rows, (3, 3), {0, 1}), Fraction(4, 3))
        self.assertIsNone(scale(rows, (0, 3), {0, 1}))
        self.assertEqual(scale([(0, 2)], (0, 3), {0}), 0)
        with self.assertRaises(ValueError):
            frontier([(2, 3), (1,)])

    def test_release(self):
        self.assertIsNone(serve([4, 2, 1, 1], [(0, 2, 5)])[0])
        self.assertEqual(serve([4, 2, 1, 1], [(1, 2, 5)])[0], 2)
        self.assertEqual(serve([1, 1, 2, 4], [(0, 2, 5)])[0], 2)
        self.assertIsNone(serve([1, 1, 1], [(0, 3, 2), (1, 2, 1)])[0])
        with self.assertRaises(ValueError):
            serve([2], [(0, 2, 1)])

    def test_against_exhaustive(self):
        # Every job combination on three one-unit slots, permitting preemption.
        options = [(r, d, n) for r in range(3) for d in range(r+1, 4) for n in (1, 2)]
        for jobs in itertools.product(options, repeat=2):
            feasible = any(all(sum(order[t] == i for t in range(r, d)) >= need
                               for i, (r, d, need) in enumerate(jobs))
                           for order in itertools.product((-1, 0, 1), repeat=3))
            self.assertEqual(serve([1, 1, 1], jobs)[0] is None, feasible)
