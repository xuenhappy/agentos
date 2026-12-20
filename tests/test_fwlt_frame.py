import unittest
from dataclasses import replace
from fwlt_frame import Item, Frame, admit, advance, publish


class FrameChecks(unittest.TestCase):
    a = Item('path', 1, 0, 10, 2, 1)
    b = Item('door', 1, 0, 10, 2, -1)

    def test_priority_and_determinism(self):
        self.assertEqual(admit([self.b, self.a], ['path'], 0, 1), (self.a,))
        self.assertEqual(admit([self.a, self.b], [], 0, 1), (self.b,))
        self.assertEqual(admit([self.b, self.a], [], 0, 1), (self.b,))
        self.assertEqual(admit([self.a, self.a], [], 0, 2), (self.a,))
        with self.assertRaises(BufferError):
            admit([self.a, self.b], ['path', 'door'], 0, 1)

    def test_revision(self):
        with self.assertRaises(ValueError):
            admit([self.a, replace(self.a, value=0)], [], 0, 1)
        for change in [dict(allowed=False), dict(expires=2)]:
            new = replace(self.a, revision=2, arrives=1, **change)
            self.assertEqual(admit([new, self.a], ['path'], 0, 1), (self.a,))
            with self.assertRaises(LookupError):
                admit([new, self.a], ['path'], 2, 1)

    def test_publish(self):
        v = Frame()
        next_v = advance(v, [self.a])
        self.assertEqual(next_v, Frame(1, (.1, .1), (.1, .1)))
        self.assertEqual(publish(v, next_v, (self.a,), (self.a,)), next_v)
        for old, live in [(v, ()), (v, (self.b,)), (next_v, (self.a,))]:
            with self.assertRaises(RuntimeError):
                publish(old, next_v, (self.a,), live)
        self.assertEqual(v.draft, (0, 0))

    def test_limits(self):
        v = Frame()
        for k in range(100):
            v = advance(v, [self.a if k % 2 else self.b])
            self.assertEqual((len(v.draft), len(v.outputs)), (2, 2))
            self.assertTrue(all(-1 <= x <= 1 for x in v.draft + v.outputs))
        with self.assertRaises(ValueError):
            advance(v, [self.a], float('nan'))
        with self.assertRaises(ValueError):
            advance(v, [replace(self.a, value=float('nan'))])
