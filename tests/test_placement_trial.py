import unittest
from placement_trial import run


class PlacementTrial(unittest.TestCase):
    def test_cache_matching(self):
        self.assertEqual(run("cache")["spent"], run("relation")["spent"])
        self.assertEqual(run("cache")["hits"], 4)

    def test_delayed(self):
        self.assertEqual(run("cache", 1)["new_good"], 0)
        self.assertEqual(run("relation", 1)["new_good"], 4)
        self.assertEqual(run("explicit", 1)["correct"], 8)

    def test_wrong_binding(self):
        a, b = run("relation"), run("shuffled")
        self.assertEqual(a["spent"], b["spent"])
        self.assertEqual(b["correct"], 4)

    def test_deadline(self):
        self.assertEqual(run("history")["on_time_correct"], 8)
        self.assertEqual(run("relation", 2)["on_time_correct"], 8)
        self.assertEqual(run("relation", 3)["on_time_correct"], 0)
        self.assertEqual(run("relation", 3)["correct"], 8)

    def test_amortized(self):
        self.assertEqual(run("relation", copies=2)["spent"], 56)
        self.assertEqual(run("cache", copies=2)["spent"], 64)
        self.assertFalse(run("relation", 7)["within_budget"])

    def test_invalid(self):
        for args in (("mystery",), ("cache", -1), ("relation", 0, 0)):
            with self.assertRaises(ValueError):
                run(*args)

