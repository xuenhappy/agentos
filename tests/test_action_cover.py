import unittest

from action_cover import ALLOWED, BLIND, THIRD, TIMES, evaluate, example


class ActionCoverTests(unittest.TestCase):
    def test_pairwise_not_global(self):
        for row in range(3):
            self.assertTrue(set(ALLOWED[row]) & set(ALLOWED[(row + 1) % 3]))
        blind = example()["blind"]
        self.assertFalse(blind["sufficient"])
        self.assertEqual(blind["uniform_upper_bound"], "2/3")
        self.assertIsNone(blind["blocks"][0]["certified"])

    def test_one_bit_is_sufficient(self):
        result = example()["work"]
        self.assertTrue(result["sufficient"])
        self.assertEqual([b["certified"] for b in result["blocks"]], ["B", "A"])

    def test_deadline_inclusive(self):
        report = example()
        self.assertTrue(report["episode"]["sufficient"])
        self.assertFalse(report["external"]["sufficient"])
        self.assertEqual(report["external"]["uniform_upper_bound"], "0")

    def test_nonuniform_duration(self):
        result = evaluate(ALLOWED, THIRD, (3, 2, 2), 3)
        self.assertEqual([b["certified"] for b in result["blocks"]], ["B", "C"])

    def test_impossible_state(self):
        result = evaluate(((), ALLOWED[1], ALLOWED[2]), (0, 1, 2), TIMES, 5)
        self.assertFalse(result["sufficient"])
        self.assertEqual(result["uniform_upper_bound"], "2/3")

    def test_invalid_domains(self):
        for allowed, readings, durations, limit in [
                (ALLOWED, BLIND, TIMES, -1), (ALLOWED, THIRD, TIMES, 2.5),
                (ALLOWED, (0,), TIMES, 5), (ALLOWED, THIRD, (2,), 5),
                ((("D",),), (1,), TIMES, 5), ((), (), TIMES, 0)]:
            with self.assertRaises(ValueError):
                evaluate(allowed, readings, durations, limit)

