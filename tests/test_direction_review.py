import unittest
from dataclasses import replace

from direction_review import fixture, preference, review


class DirectionTest(unittest.TestCase):
    def test_guarded_preferences(self):
        self.assertAlmostEqual(preference(.7, .5, .5), .645656306)
        self.assertEqual(preference(.7, .5, 1., False), 0.)
        self.assertAlmostEqual(preference(1000, 1000, 0), .5)
        with self.assertRaises(ValueError):
            preference(0, 1, float("nan"))

    def test_paired_block_gate(self):
        rows = fixture()
        tag, proposal = review(rows[::-1], .5)
        self.assertEqual(tag, "proposal")
        self.assertAlmostEqual(proposal, .516)
        self.assertEqual(review(rows[:1], .5), ("missing", .5))
        high_average = rows.copy()
        high_average[2] = replace(rows[2], performance=.20)
        high_average[5] = replace(rows[5], performance=.02)
        self.assertGreater(sum(p.margin() for p in high_average) / 6, .06)
        self.assertEqual(review(high_average, .5), ("counterexample", .5))
        for reason, kwargs in (("veto", {"protected": False}),
                               ("lower-layer", {"local_cause": True}),
                               ("lower-layer", {"identity_checked": False}),
                               ("counterexample", {"performance": .02})):
            self.assertEqual(review(rows[:-1]+[replace(rows[-1], **kwargs)], .5),
                             (reason, .5))

    def test_caps_reuse_and_low_gain(self):
        rows = fixture()
        self.assertEqual(review([replace(p, performance=1) for p in rows], .99),
                         ("proposal", 1.))
        self.assertEqual(review([replace(p, performance=.05) for p in rows], .5),
                         ("weak", .5))
        for k in ({"source": rows[0].source}, {"period": 2},
                  {"instability": float("inf")}):
            with self.assertRaises(ValueError):
                review(rows[:-1]+[replace(rows[-1], **k)], .5)
