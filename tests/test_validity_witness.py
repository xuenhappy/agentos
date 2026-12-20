import itertools
import unittest
from fractions import Fraction

from validity_witness import scan


class WitnessTest(unittest.TestCase):
    def test_bounds_by_enumerating_completions(self):
        # 4 observations with missing values. Each completed grid uses a
        # denominator of 2, so all possible crossing and admission cases occur.
        for rest in itertools.product((None, 0, 1, 2), repeat=3):
            points = (2,) + rest
            rows = (None if v is None else (v, 2) for v in points)
            result = scan(rows, Fraction(1, 2))
            guesses = [list(range(3)) if s is None else [s] for s in points]
            completed = list(itertools.product(*guesses))
            hits = [next((i for i, s in enumerate(seq) if s <= 1), 4)
                    for seq in completed]
            self.assertEqual(result.earliest_possible, min(hits))
            self.assertEqual(result.first_observed, max(hits) if max(hits) < 4 else None)
            passed = {min(seq) >= 1 for seq in completed}
            expected = "unknown" if len(passed) > 1 else "pass" if True in passed else "fail"
            self.assertEqual(result.through_status, expected)

    def test_zero_missing_initial(self):
        self.assertEqual(scan([(0, 1)], Fraction(1)).half_status, "undefined")
        r = scan([None, (1, 2)], Fraction(1, 2))
        self.assertEqual((r.half_status, r.through_status), ("unknown_initial", "unknown"))

    def test_odd_counts_and_unequal_denominators(self):
        self.assertEqual(scan([(9, 10), (5, 10), (4, 10)], Fraction(1)).first_observed, 2)
        r = scan([(9, 10), (5, 6), (9, 20)], Fraction(9, 20))
        self.assertEqual((r.first_observed, r.through_status), (2, "pass"))

    def test_recovery_and_gaps(self):
        self.assertEqual(scan([(10, 10), (6, 10), (9, 10)], Fraction(4, 5)).half_status,
                         "right_censored")
        r = scan([(10, 10), (8, 10), None, (4, 10), (7, 10)], Fraction(4, 5))
        self.assertEqual((r.half_status, r.earliest_possible, r.first_observed),
                         ("interval", 2, 3))
        self.assertEqual(scan([(10, 10), (4, 10), None], Fraction(1)).half_status, "exact")
        self.assertEqual(scan([(10, 10), None], Fraction(1)).half_status, "incomplete")

    def test_invalid_rows(self):
        for bad in [[], [(0, 0)], [(-1, 1)], [(5, 4)], [(True, 1)], [(1, 2.0)]]:
            with self.assertRaises(ValueError):
                scan(bad, Fraction(1))
        with self.assertRaises(ValueError):
            scan([(1, 1)], Fraction(0))


if __name__ == "__main__":
    unittest.main()
