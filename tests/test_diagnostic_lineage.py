from dataclasses import replace
import unittest
from diagnostic_lineage import DOMAIN, advise, fixture, supported


class Diagnostics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = fixture("first", 3)
        cls.b = fixture("second", 5, 90, 4)

    def test_full_equivalence(self):
        self.assertEqual(self.b.rows, 10)
        self.assertTrue(self.a.verified and self.b.verified)
        self.assertTrue(self.b.before > 0 and self.b.after > 0)

    def test_all_must_improve(self):
        one = replace(self.a, before=5, after=4)
        two = replace(self.b, before=9, after=8)
        self.assertTrue(supported([one], [two]))
        self.assertFalse(supported([one], [replace(two, after=9)]))
        self.assertFalse(supported([one], [replace(two, verified=False)]))

    def test_overlap(self):
        with self.assertRaises(ValueError):
            supported([self.a], [self.a])
        with self.assertRaises(ValueError):
            supported([], [self.a])

    def test_schema_version(self):
        self.assertEqual(advise(True, DOMAIN, True), "collect_readonly")
        self.assertEqual(advise(True, ("new",) + DOMAIN[1:], True), "review")
        self.assertFalse(supported([self.a], [replace(self.b, domain=())]))

    def test_revoked(self):
        self.assertEqual(advise(True, DOMAIN, False), "stop")
        self.assertEqual(advise(False, (), False), "stop")
        self.assertEqual(advise(False, DOMAIN, True), "review")

    def test_invalid_or_wide(self):
        with self.assertRaises(ValueError):
            fixture("missing", 2, 107)
        self.assertEqual(fixture("all", 1, 0).rows, 100)

