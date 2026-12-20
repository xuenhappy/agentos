import unittest
from stable_ports import Gauge, PORTS, route, step, run


class StablePorts(unittest.TestCase):
    def test_history_and_disconnection(self):
        a, b = run()
        self.assertEqual([a["live"], b["live"]], ["lower", "upper"])
        for row in (a, b):
            self.assertEqual(row["restored"], row["live"])
            self.assertEqual(row["blocked"], "upper")
            self.assertEqual(row["disconnected"], "unknown")

    def test_fixed_and_active_edges(self):
        s, _, _, active = step(Gauge(), 52, 49)
        self.assertTrue(set(active) < PORTS)
        self.assertEqual(set(step(s, 52, 49)[3]), PORTS)
        self.assertIs(step(s, 52)[0], s)
        with self.assertRaises(PermissionError):
            route("work", "episode", "verified_pair")

    def test_threshold_and_reversal(self):
        s = step(Gauge(), 52, 50)[0]
        self.assertEqual(step(s, 52)[1], "upper")
        s = step(Gauge(), 52, 49)[0]
        s = step(s, 52, 55)[0]
        self.assertEqual(step(s, 52)[1], "upper")
        with self.assertRaises(ValueError):
            Gauge.restore('{"n":1,"bias_sum":3,"last":[52,55]}')
        with self.assertRaises(ValueError):
            step(s, 52, True)
