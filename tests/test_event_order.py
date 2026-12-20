import unittest
from dataclasses import replace
from graphlib import CycleError

from event_order import before, budget, samples, view


class TemporalTest(unittest.TestCase):
    def test_cutoff_and_ties(self):
        rows = samples()
        pred, times = view(rows, 6)
        self.assertEqual(set(times), {"B", "C"})
        with self.assertRaises(KeyError):
            before(pred, "A", "C")
        pred, times = view(rows[::-1] + [rows[0]], 8)
        self.assertEqual(times, {"A": 1, "B": 2, "C": 3, "D": 3})
        self.assertTrue(before(pred, "A", "C"))
        self.assertTrue(before(pred, "A", "D"))
        self.assertFalse(before(pred, "B", "C"))
        self.assertFalse(before(pred, "C", "B"))

    def test_conflicts_and_incomplete_chain(self):
        a, b, c, d = samples()
        with self.assertRaises(LookupError):
            view([b, c, d], 8)
        with self.assertRaises(CycleError):
            view([replace(a, after=("C",)), c], 8)
        with self.assertRaises(ValueError):
            view([a, replace(c, seq=1)], 8)
        with self.assertRaises(ValueError):
            view([a, replace(a, hi=4)], 8)
        with self.assertRaises(ValueError):
            view([replace(a, lo=3), replace(c, hi=3)], 8)

    def test_deadline_and_cancellation(self):
        self.assertEqual(budget(8, 18), 3)
        self.assertEqual(budget(8, None), 7)
        self.assertEqual(budget(15, 18), 0)
        with self.assertRaises(TimeoutError):
            budget(16, 18)
        with self.assertRaises(ValueError):
            budget(8, 18, step=0)
