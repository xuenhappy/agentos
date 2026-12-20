from fractions import Fraction
import unittest
from delay_boundary import replay, stable


class DelayExamples(unittest.TestCase):
    def test_no_lag(self):
        self.assertEqual(replay("5/4", 0, 4), [Fraction(-1, 4)**i for i in range(5)])

    def test_boundary_period(self):
        self.assertEqual(replay(1, 1, 12), [1, 0, -1, -1, 0, 1]*2 + [1])

    def test_repeated_root(self):
        self.assertTrue(stable("1/4", 1))
        self.assertLess(abs(replay("1/4", 1, 20)[-1]), Fraction(1, 1000))

    def test_interior_and_boundary(self):
        for lag in (0, 1):
            self.assertFalse(stable(0, lag))
            self.assertFalse(stable(2-lag, lag))
            self.assertTrue(stable("3/4", lag))

    def test_gain_with_one_delay(self):
        self.assertFalse(stable("5/4", 1))
        self.assertTrue(stable("5/4", 0))
        self.assertEqual(replay("5/4", 1, 2)[-1], Fraction(-3, 2))

    def test_scope(self):
        with self.assertRaises(ValueError):
            stable(1, 2)
        with self.assertRaises(ValueError):
            replay(1, 0, -1)

