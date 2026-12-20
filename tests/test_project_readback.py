"""Appendix D. Exhaustive oracle has no Bellman pruning or time/space cutoff."""
from dataclasses import replace
from itertools import combinations, product
from pathlib import Path
import json
import unittest

from project_readback import (
    ALL, COST, INITIAL, KEY, STATES, Observation, demo, label, read, signatures,
    solve, verify, walk,
)


def independent_trees(bits, fields):
    labels = {0 if p == 0 or v == 0 else 1+a for p, v, a in bits}
    if len(labels) == 1:
        yield next(iter(labels))
        return
    yield None
    for f in fields:
        parts = [[], []]
        for p, v, a in bits:
            result = dict(P=p, V=v, A=a, B=min(p, v))[f]
            parts[result].append((p, v, a))
        if all(parts):
            keep = tuple(k for k in fields if k != f)
            for l, r in product(*(independent_trees(x, keep) for x in parts)):
                yield f, l, r


def totals(tree):
    n = paid = worst = peak = 0
    for p, v, a in STATES:
        details = dict(P=(p, 1, 1), V=(v, 3, 3), A=(a, 2, 2), B=(p & v, 3, 5))
        branch = tree
        retained = spent = 0
        while isinstance(branch, tuple):
            f, lo, hi = branch
            val, dt, active = details[f]
            peak = max(peak, retained+active)
            retained += 1
            spent += dt
            branch = hi if val else lo
        if branch is not None:
            assert branch == (1+a if p and v else 0)
            n += 1
        worst = max(worst, spent)
        paid += spent
    return n, paid, worst, peak


class ReadbackTests(unittest.TestCase):
    def test_exact_reference(self):
        self.assertEqual(len(list(independent_trees(STATES, ALL))), 95)
        self.assertEqual(solve(6, 4).tree, ("P", 0, ("V", 0, ("A", 1, 2))))
        self.assertEqual(solve(5, 5).tree, ("B", 0, ("A", 1, 2)))
        self.assertEqual(solve(5, 4).tree, ("P", 0, ("V", 0, None)))
        self.assertEqual(solve(5, 5, ("P", "V", "A")).hits, 6)
        self.assertEqual(solve(6, 3).total, 36)
        for deadline, slots, area in ((6, 4, 72), (6, 3, 108), (5, 5, 132)):
            tree = solve(deadline, slots).tree
            self.assertEqual(sum(walk(tree, i)["slot_ticks"] for i in INITIAL), area)

    def test_all_budgets_and_permissions(self):
        for size in range(5):
            for fields in combinations(ALL, size):
                oracle = [totals(t) for t in independent_trees(STATES, fields)]
                for d, s in product(range(8), range(7)):
                    target = min((-h, t) for h, t, w, m in oracle if w <= d and m <= s)
                    q = solve(d, s, fields)
                    self.assertEqual((-q.hits, q.total), target)
                    self.assertEqual(totals(q.tree), (q.hits, q.total, q.worst, q.peak))
                    self.assertLessEqual(q.worst, d)
                    self.assertLessEqual(q.peak, s)

    def test_nominal_evidence(self):
        for d, s in product(range(8), range(7)):
            q = solve(d, s)
            for i in INITIAL:
                route = walk(q.tree, i)
                records = []
                t = 0
                for f in route["path"]:
                    end = t + COST[f][0]
                    kind = "joint" if f == "B" else "observed"
                    refs = ("p", "v") if f == "B" else (f,)
                    records.append(Observation(f, read(i, f), KEY, kind, refs, t, end))
                    t = end
                self.assertEqual(route["ticks"], t)
                ans = route["answer"]
                if ans is not None:
                    self.assertEqual(ans, label(i))
                verdict = "pending" if ans is None else "resolved"
                self.assertEqual(verify(records, t, d, d), (verdict, ans))

    def test_current_vs_future(self):
        self.assertEqual(len(set(map(label, INITIAL))), 3)
        self.assertEqual(len(set(signatures())), 8)
        for i, (p, v, a) in enumerate(STATES):
            y = 1+a
            self.assertEqual(signatures()[i], (y*p*v, y*v, y*p, y))

    def test_rejected_evidence(self):
        b = Observation("B", 1, KEY, "joint", ("actual-1", "actual-2"), 0, 3)
        a = Observation("A", 1, KEY, "observed", ("actual-3",), 3, 5)
        self.assertEqual(verify((b, a), 5, 5, 5), ("resolved", 2))
        self.assertEqual(verify((b, a), 5, 5, 4), ("invalid-time", None))
        self.assertEqual(verify((b, a), 5, 4, 5), ("expired", None))
        self.assertEqual(verify((b, a), 5, 5, 5, permit=("A",)), ("denied", None))
        tests = (
            (replace(b, kind="prediction"), "wrong-kind"),
            (replace(b, evidence=("p", "p")), "missing-evidence"),
            (replace(b, value=True), "invalid-value"),
            (replace(b, key=KEY[:4]+(202, 73)), "wrong-key"),
            (replace(b, delivered=6), "invalid-time"),
        )
        for record, reason in tests:
            self.assertEqual(verify((record, a), 5, 5, 5), (reason, None))
        p = Observation("P", 0, KEY, "observed", ("p0",), 0, 1)
        self.assertEqual(verify((b, p), 5, 5, 5), ("conflict", None))
        self.assertEqual(verify((p, p), 5, 5, 5), ("duplicate", None))
        self.assertEqual(verify((), 5, 5, 5), ("pending", None))
        # Each snapshot fails the publication condition. Mixing fields would
        # invent a completed release, even with fresh observations.
        key202 = KEY[:4]+(202, 73)
        def snapshot(i, key):
            return tuple(Observation(f, read(i, f), key, "observed", (f,), s, t)
                         for f, s, t in (("P", 0, 1), ("V", 1, 4), ("A", 4, 6)))
        old, new = snapshot(5, KEY), snapshot(3, key202)
        self.assertEqual(verify(old, 6, 6, 6), ("resolved", 0))
        self.assertEqual(verify(new, 6, 6, 6, key=key202), ("resolved", 0))
        mixed = old[:1]+new[1:]
        self.assertEqual(tuple(o.value for o in mixed), (1, 1, 1))
        self.assertEqual(verify(mixed, 6, 6, 6), ("wrong-key", None))

    def test_invalid(self):
        for bad in (-1, 2.5, True):
            with self.assertRaises(ValueError):
                solve(bad, 4)
        for fields in (("P", "P"), ("X",)):
            with self.assertRaises(ValueError):
                solve(2, 3, fields)

    def test_example(self):
        saved = Path(__file__).resolve().parents[1] / "examples" / "project_readback.json"
        self.assertEqual(json.loads(json.dumps(demo())), json.loads(saved.read_text()))


if __name__ == "__main__":
    unittest.main()
