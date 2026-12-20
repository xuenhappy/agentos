"""Check chapter 70 with an independent permutation oracle."""
import itertools
import json
from pathlib import Path
from random import Random
import unittest

from route_frontier import Step, Verified, ROUTE, optimum, demo


def simulate(order):
    closed = set()
    peak = 0
    for j, step in enumerate(order):
        if not set(step.parents) <= closed:
            return None
        needed = {p for later in order[j:] for p in later.parents}
        live = sum(s.output for s in order[:j] if s.key in needed)
        peak = max(peak, live + step.output + step.scratch)
        closed.add(step.key)
    return peak


class TestFrontier(unittest.TestCase):
    def test_enumeration(self):
        rng = Random(70)
        for n in range(1, 7):
            for _ in range(18):
                rows = [Step(str(i), tuple(str(j) for j in range(i) if rng.randrange(2)),
                             rng.randrange(4), rng.randrange(3)) for i in range(n)]
                rng.shuffle(rows)
                expected = min(v for p in itertools.permutations(rows)
                               if (v := simulate(p)) is not None)
                out = optimum(rows)
                index = {s.key:s for s in rows}
                order = [index[r['step']] for r in out['schedule']]
                self.assertCountEqual(order, rows)
                self.assertEqual(out['min_peak'], expected)
                self.assertEqual(simulate(order), expected)

    def test_route(self):
        self.assertEqual(simulate(ROUTE), 9)
        self.assertEqual(optimum(ROUTE)['min_peak'], 6)
        out = demo()
        self.assertEqual(out['late_receipt'], 'stale')
        self.assertEqual(out['invalidate'], ['heat','thermal','final'])
        self.assertEqual(out['ready_after_change'], ['heat'])
        self.assertEqual(out, json.loads((Path(__file__).resolve().parents[1] /
                                         'examples' / 'route_frontier.json').read_text()))

    def test_retry(self):
        gate = Verified(ROUTE)
        with self.assertRaises(ValueError):
            gate.begin('path')
        first = gate.begin('site')
        self.assertEqual(gate.receive('site', first, False), 'retry')
        self.assertNotIn('path', gate.ready())
        second = gate.begin('site')
        self.assertEqual(gate.receive('site', first, True), 'stale')
        self.assertEqual(gate.receive('site', second, True), 'accepted')
        self.assertIn('path', gate.ready())
        self.assertEqual(gate.receive('site', second, True), 'stale')

    def test_diamond(self):
        gate = Verified(ROUTE)
        for key in ['site','path','heat','power','thermal','battery','final']:
            self.assertEqual(gate.receive(key,gate.begin(key),True), 'accepted')
        self.assertEqual(gate.invalidate('path'), ['path','thermal','battery','final'])
        self.assertEqual(gate.ready(), ['path'])

    def test_malformed(self):
        for rows in ([Step('a', ('a',), 0)], [Step('a', ('b',), 0)],
                     [Step('a', (), 0), Step('a', (), 1)], [Step('a', (), -1)],
                     [Step('a', ('b',), 0), Step('b', ('a',), 1)]):
            for check in (optimum, Verified):
                with self.assertRaises(ValueError):
                    check(rows)
        self.assertEqual(optimum([]), {'min_peak':0,'schedule':[]})
