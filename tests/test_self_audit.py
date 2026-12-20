import unittest
from dataclasses import replace

from self_audit import Hysteresis, Trial, audit, trials


class AuditTest(unittest.TestCase):
    def test_actor_and_body_separation(self):
        rows = trials()
        reference = audit(rows, "A", "old")
        more = rows + [rows[0], Trial(89, "A", "old", "wet", 5, "B", True)]
        self.assertEqual(audit(more[::-1], "A", "old"), reference)
        self.assertEqual(audit(more, "A", "new"), {})
        self.assertEqual(audit(more, "A", "old", 7), {})
        self.assertGreater(reference["wet"][0], reference["wet"][1])
        with self.assertRaises(ValueError):
            audit(rows + [replace(rows[0], success=False)], "A", "old")

    def test_missing_and_empty_samples(self):
        self.assertIsNone(audit(trials()[:2], "A", "old")["dry"])
        self.assertEqual(audit(trials()[-8:], "A", "old")["wet"], (None, 0., 0, 4))

    def test_deadband_and_reset(self):
        gate = Hysteresis()
        data = [.9, .85, .6, .3, .5, .4, .2]
        self.assertEqual([int(gate.update(i, v)) for i, v in enumerate(data)],
                         [0, 1, 1, 1, 1, 1, 0])
        self.assertFalse(gate.update(7, .95))
        self.assertFalse(gate.update(9, .95))
        self.assertFalse(gate.update(10, None))
        with self.assertRaises(ValueError):
            gate.update(10, .9)
