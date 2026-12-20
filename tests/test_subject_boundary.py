import os
import unittest
from dataclasses import replace
from itertools import product
from subject_boundary import Service, child_readback


class Boundary(unittest.TestCase):
    def ready(self):
        s = Service()
        s.reset()
        self.assertFalse(s.attach(0, 3))
        self.assertFalse(s.attach(1, 2))
        self.assertTrue(s.attach(1, 3))
        s.healthy = True
        return s

    def test_cross_epoch(self):
        s = self.ready()
        self.assertEqual(s.issue(True,True,True), 'send')
        r = child_readback(s.pending)
        self.assertNotEqual(r.pid, os.getpid())
        s.reset()
        self.assertEqual(s.receive(r), 'stale')
        self.assertEqual(s.issue(True,True,True), 'wait')
        s.attach(2, 3)
        self.assertEqual(s.issue(True,True,True), 'wait')
        s.healthy = True
        self.assertEqual(s.issue(True,True,True), 'query')
        self.assertEqual(s.confirmed, 0)

    def test_deduplicate(self):
        s = self.ready()
        s.issue(True, True, True)
        r = child_readback(s.pending)
        self.assertEqual(s.receive(replace(r, observed=False)), 'pending')
        self.assertEqual(s.receive(replace(r, subject="B")), 'stale')
        self.assertEqual(s.receive(r), 'confirmed')
        self.assertEqual(s.receive(r), 'unmatched')
        self.assertEqual(s.confirmed, 1)

    def test_gate(self):
        for flags in product((True, False), repeat=3):
            self.assertEqual(self.ready().issue(*flags), 'send' if all(flags) else 'deny')
