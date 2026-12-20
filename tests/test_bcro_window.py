"""Small exact checks for the chapter 73 controller."""
from fractions import Fraction as F
from pathlib import Path
import json
import unittest
from bcro_window import Event, demo, solve


class TestWindow(unittest.TestCase):
    def test_example(self):
        out = demo()
        path = Path(__file__).resolve().parents[1] / 'examples' / 'bcro_window.json'
        self.assertEqual(json.loads(path.read_text()), out)
        self.assertEqual(out['3']['initial']['value'], '8')
        self.assertEqual(out['3']['after_send']['decision'], 'review')
        self.assertEqual(out['2']['initial']['value'], '7')
        self.assertFalse(out['1']['feasible'])
        self.assertIn(['change_setting','forbidden'], out['3']['initial']['excluded'])

    def test_obligation(self):
        action = Event('rush', 0, ((F(99,100), 'done', 1000), (F(1,100), 'late', 0)))
        value, table = solve([{'x':[action]}], {'done'}, 'x', 0, 0)
        self.assertIsNone(value)
        self.assertIn('late', table[0, 'x', 0]['excluded'][0][1])

    def test_negative(self):
        event = Event('pay', 0, ((1, 'done', -3),))
        self.assertEqual(solve([{'x':[event]}], {'done'}, 'x', 0, 0)[0], -3)

    def test_peak(self):
        event = Event('heavy', 2, ((1, 'done', 1),))
        self.assertIsNone(solve([{'x':[event]}], {'done'}, 'x', 20, 1)[0])

    def test_empty_and_terminal(self):
        self.assertEqual(solve([], {'ok'}, 'ok', 0, 0)[0], 0)
        self.assertIsNone(solve([{'x':[]}], {'ok'}, 'x', 0, 0)[0])

    def test_invalid(self):
        for args in [(-1, ((1,'dest',1),)), (0, ((F(1,3),'dest',1),)), (1, ())]:
            with self.assertRaises(ValueError):
                Event('invalid', *args)
