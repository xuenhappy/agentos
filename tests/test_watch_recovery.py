"""An independent closed-form check of chapter 76's tick accounting."""
import json
from pathlib import Path
import unittest

from watch_recovery import run, demo, MODES


class TestWatch(unittest.TestCase):
    def test_idle_and_repair(self):
        for quiet in range(4, 61):
            blocks, phase = divmod(quiet, 4)
            idle = (quiet * 2, quiet, quiet + 2 * blocks + 2*(blocks - 1) + min(2, phase))
            lag = (1, 3, max(0, 2 - phase) + 1)
            for mode, charge, delay in zip(MODES, idle, lag):
                r = run(mode, quiet, 300, 3)
                self.assertEqual((r.quiet_cost, r.delay, r.spent),
                                 (charge, delay, charge + delay))
                self.assertEqual(r.status, 'ok')

    def test_budget(self):
        for mode in MODES:
            for b in range(42):
                for quiet in range(21):
                    r = run(mode, quiet, b, 1)
                    self.assertLessEqual(r.spent, b)
                    safe = run(mode, quiet, 120, 1)
                    if b >= safe.spent:
                        self.assertEqual((r.delay, r.status), (safe.delay, safe.status))
                    else:
                        self.assertIn(r.status, ('limit','idle_limit'))
                        self.assertIsNone(r.delay)

    def test_after_reset(self):
        self.assertEqual([run("reset", k, 80, 1).delay for k in range(12,16)], [3,2,1,1])

    def test_unfunded_tick_cannot_change_binding(self):
        # Stop just before discarding the binding or before either rebuild step.
        for quiet, budget, spent, missing in [(4, 3, 3, 0), (4, 5, 3, 0),
                                               (5, 7, 6, 2), (6, 9, 8, 1)]:
            with self.subTest(quiet=quiet, budget=budget):
                r = run('reset', quiet, budget, 3)
                self.assertEqual(r.status, 'idle_limit')
                self.assertEqual((r.spent, r.quiet_cost, r.repair), (spent, spent, missing))

    def test_deadline(self):
        self.assertEqual(run('wake', 4, 12, 2).status, 'late')
        self.assertEqual(run('wake', 4, 12, 3).status, 'ok')
        self.assertEqual(run('wake', 4, 6, 3).status, 'limit')

    def test_grid(self):
        data = demo()
        self.assertEqual(data, json.loads((Path(__file__).resolve().parents[1] /
                                          'examples' / 'watch_recovery.json').read_text()))
        self.assertEqual(len(data['runs']), 96)
        self.assertTrue(all(sum(t.values()) == 8 for t in data['grid'].values()))

    def test_reject(self):
        for args in [('other', 0, 0, 0), ('wake', -1, 0, 0), ('reset', 3, 1, 1, 2)]:
            with self.assertRaises(ValueError):
                run(*args)
