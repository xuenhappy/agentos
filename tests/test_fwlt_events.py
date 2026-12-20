import unittest
import math
from fwlt_events import Gate, relax, trace


class EventChecks(unittest.TestCase):
    def test_time(self):
        x = 0.
        for dt in (0, 15, 40, 45):
            x = relax(x, 1, dt, 100)
        self.assertAlmostEqual(x, 1 - math.exp(-1))
        for dt in (-1, math.nan, math.inf):
            with self.assertRaises(ValueError):
                relax(0, 1, dt, 1)

    def test_replay(self):
        data = list(trace())
        self.assertEqual([k for k, _, _, op in data if op == 'emit'], [3, 14])
        self.assertEqual([k for k, _, cb, _ in data if 'report' in cb], [4, 8, 12, 16])
        self.assertEqual([k for k, _, cb, _ in data if 'probe' in cb], [3, 14])

    def test_inhibit(self):
        gate = Gate()
        for kw, reason in [(dict(need=False), 'quiet'), (dict(proof=False), 'pending'),
                           (dict(free=False), 'wait'), (dict(authorized=False), 'denied'),
                           (dict(limit=0), 'exhausted'), (dict(deadline=1, reserve=1), 'expired')]:
            g, op = gate.sample(1, 1, .4, **kw)
            self.assertTrue(g.armed and g.count == 0)
            self.assertEqual(op, reason)

    def test_hysteresis(self):
        gate, op = Gate().sample(1, 1, .4)
        self.assertEqual(op, 'emit')
        gate, op = gate.sample(2, 2, .42)
        self.assertEqual(op, 'quiet')
        self.assertFalse(gate.sample(2, 1, .1)[0].armed)
        gate, _ = gate.sample(2, 3, .2)
        self.assertTrue(gate.armed)
        self.assertEqual(gate.sample(2, 4, 1)[1], 'wait')
        self.assertEqual(gate.sample(3, 1, 1)[1], 'old')
        self.assertEqual(gate.sample(3, 4, 1)[1], 'emit')
        with self.assertRaises(ValueError):
            gate.sample(1, 2, .5)
        with self.assertRaises(ValueError):
            gate.sample(3, 3, .5, gap=0)
