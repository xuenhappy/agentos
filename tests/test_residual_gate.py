import unittest
from dataclasses import replace

from residual_gate import Gate, fixture, shadow


class GateTest(unittest.TestCase):
    def test_both_directions_and_hysteresis(self):
        for x in (.6, -.6):
            g = Gate()
            self.assertEqual([g.tick(i, x) for i in range(4)], ["local"]*3+["drift"])
            self.assertFalse(g.acknowledge())
            for i in range(4, 8):
                self.assertEqual(g.tick(i, 0.), "held")
            self.assertTrue(g.acknowledge())
            self.assertEqual(g.tick(8, 0.), "local")

    def test_priority(self):
        self.assertEqual(Gate().tick(0, 0., margin=0.), "protect")
        self.assertEqual(Gate().tick(0, 0., authorized=False), "authorization")
        self.assertEqual(Gate().tick(0, 0., confidence=.6), "domain")
        self.assertEqual(Gate().tick(0, .95), "local")
        self.assertEqual(Gate().tick(1, 0.), "incomplete")
        self.assertEqual(Gate().tick(0, float("nan")), "incomplete")
        self.assertEqual(Gate().tick(0, float("nan"), hard=True), "protect")

    def test_shadow(self):
        rows = fixture()
        self.assertEqual(shadow(rows), "candidate")
        self.assertEqual(shadow(rows[:-1]), "missing")
        self.assertEqual(shadow(rows[:-1]+[replace(rows[-1], exit_ok=False)]), "exit-failed")
        self.assertEqual(shadow([replace(rows[0], ok=False)]+rows[1:]), "regression")
        self.assertEqual(shadow([replace(rows[0], saved=-4.)]+rows[1:]), "no-benefit")
        with self.assertRaises(ValueError):
            shadow(rows+[rows[0]])
