"""Appendix D. Bounded serial acquisition for a report release.
Finite reference model, independent of the filesystem and clock of the host.
The provider of B attests an actual joint P,V read, not an inference or an offer.
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from fractions import Fraction
import json

STATES = tuple(product((0, 1), repeat=3))  # release, verified content, credited writer
COST = {"P": (1, 1), "V": (3, 3), "A": (2, 2), "B": (3, 5)}
ALL = tuple(COST)
INITIAL = tuple(range(len(STATES)))


def read(i, field):
    p, v, a = STATES[i]
    return {"P": p, "V": v, "A": a, "B": p*v}[field]


def label(i):
    return read(i, "B")*(1 + read(i, "A"))


def signatures():
    # Events set P and/or V true while keeping the other facts unchanged.
    return tuple(tuple(label(i | mask) for mask in (0, 4, 2, 6)) for i in INITIAL)


@dataclass(frozen=True)
class Plan:
    hits: int                    # states answered without guesswork
    total: int                   # sum of times over all states in this branch
    worst: int
    peak: int
    tree: object                 # integer leaf, None for unknown, or (field, lo, hi)

    def export(self):
        return dict(hits=self.hits, sum_ticks=self.total, mean=str(Fraction(self.total, 8)),
                    worst=self.worst, peak=self.peak, tree=self.tree)


def _budget(*args):
    if any(type(x) is not int or x < 0 for x in args):
        raise ValueError("nonnegative integer budget required")


def _fields(fields):
    fields = tuple(fields)
    if len(set(fields)) != len(fields) or any(f not in ALL for f in fields):
        raise ValueError("invalid fields")
    return fields


def solve(deadline, slots, fields=ALL):
    """Maximize exact coverage, then minimize total time, then prefer P,V,A,B.

    Terminal reporting is included in the fixed overhead. Each completed test
    retains one slot for the next test. The test workspace includes its output.
    The prior on the eight rows is uniform. No guessing, parallelism, or eviction.
    """
    _budget(deadline, slots)
    fields = _fields(fields)

    @lru_cache(None)
    def visit(rows, left, time, space):
        answers = {label(i) for i in rows}
        if len(answers) == 1:
            return Plan(len(rows), 0, 0, 0, answers.pop())
        best = Plan(0, 0, 0, 0, None)
        for f in left:
            ticks, size = COST[f]
            if ticks > time or size > space:
                continue
            lo = tuple(i for i in rows if read(i, f) == 0)
            hi = tuple(i for i in rows if read(i, f) == 1)
            if not lo or not hi:
                continue
            rest = tuple(q for q in left if q != f)
            x, y = (visit(part, rest, time - ticks, space - 1) for part in (lo, hi))
            cand = Plan(x.hits + y.hits, ticks*len(rows) + x.total + y.total,
                        ticks + max(x.worst, y.worst), max(size, 1+x.peak, 1+y.peak),
                        (f, x.tree, y.tree))
            if (-cand.hits, cand.total) < (-best.hits, best.total):
                best = cand
        return best

    return visit(INITIAL, fields, deadline, slots)


def walk(tree, i):
    if type(i) is not int or i not in INITIAL:
        raise ValueError("invalid state")
    path, elapsed, peak, slot_ticks = [], 0, 0, 0
    while isinstance(tree, (tuple, list)):
        f, zero, one = tree
        duration, required = COST[f]
        in_use = len(path) + required
        peak = max(peak, in_use)
        slot_ticks += duration * in_use
        elapsed += duration
        path.append(f)
        tree = one if read(i, f) else zero
    return dict(row=i, path="".join(path), ticks=elapsed, peak=peak,
                slot_ticks=slot_ticks, answer=tree)


@dataclass(frozen=True)
class Observation:
    field: str
    value: int
    key: tuple                 # project, object, version, generation, snapshot, request
    kind: str                  # "observed" or "joint" for the verified derived operation
    evidence: tuple            # references to the underlying observations
    sampled: int
    delivered: int


KEY = ("P", "R17", 6, 42, 201, 73)


def verify(records, now, deadline, ttl, key=KEY, permit=ALL):
    """Admission and exact implication for one immutable keyed snapshot.

    This is a checker for attested primitive measurements. It does not create
    evidence, perform authorization or independently establish authenticity.
    Times use a common clock and an inclusive deadline and age limit.
    """
    _budget(now, deadline, ttl)
    permit = _fields(permit)
    if now > deadline:
        return "expired", None
    if (type(key) is not tuple or len(key) != 6 or
            any(type(z) is not str or not z for z in key[:2])):
        raise ValueError("invalid snapshot key")
    _budget(*key[2:])
    rows, seen = INITIAL, set()
    for obs in records:
        if not isinstance(obs, Observation):
            raise ValueError("Observation expected")
        _budget(obs.sampled, obs.delivered)
        if obs.key != key or tuple(map(type, obs.key)) != tuple(map(type, key)):
            return "wrong-key", None
        field = obs.field
        if field not in permit:
            return "denied", None
        if obs.kind != ("joint" if field == "B" else "observed"):
            return "wrong-kind", None
        refs = obs.evidence
        if (not isinstance(refs, tuple) or len(refs) != (2 if field == "B" else 1)
                or any(type(s) is not str or not s for s in refs)
                or len(set(refs)) != len(refs)):
            return "missing-evidence", None
        if not obs.sampled <= obs.delivered <= now or now - obs.sampled > ttl:
            return "invalid-time", None
        if type(obs.value) is not int or obs.value not in (0, 1):
            return "invalid-value", None
        if field in seen:
            return "duplicate", None
        seen.add(field)
        rows = tuple(i for i in rows if read(i, field) == obs.value)
    if not rows:
        return "conflict", None
    answers = {label(i) for i in rows}
    if len(answers) != 1:
        return "pending", None
    return "resolved", answers.pop()


def demo():
    plans = {}
    for time, space in ((6, 4), (5, 4), (5, 5), (4, 5), (3, 5), (2, 5), (6, 3)):
        plan = solve(time, space)
        plans[f"{time}/{space}"] = plan.export()
    a = Observation("A", 1, KEY, "observed", ("commit73",), 3, 5)
    b = Observation("B", 1, KEY, "joint", ("release201", "content201"), 0, 3)
    return dict(states=[dict(bits=s, answer=label(i)) for i, s in enumerate(STATES)],
                signatures=signatures(), plans=plans,
                paths=[walk(solve(5, 5).tree, i) for i in INITIAL],
                example_verdict=verify((b, a), 5, 5, 5))


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
