"""Compile a discrete error-feedback table from a fitted scalar model, with a checked exit."""
from dataclasses import dataclass
from math import isfinite

ACTIONS = (-2, -1, 0, 1, 2)
DOMAIN = range(-6, 7)


def identify(rows):
    seen, top, bottom = set(), 0., 0.
    for key, x, u, y in rows:
        if key in seen or not all(isfinite(v) for v in (x, u, y)):
            raise ValueError("invalid training record")
        seen.add(key)
        top += u * (y - x)
        bottom += u * u
    if not bottom:
        raise ValueError("unidentified gain")
    return top / bottom


def plan(x, b):
    if type(x) is not int or x not in DOMAIN:
        raise ValueError("outside skill")
    return min(ACTIONS, key=lambda u: ((x+b*u)**2, abs(u), u))


@dataclass(frozen=True)
class BodySkill:
    gain: float
    policy: tuple
    threshold: float = 1.

    @classmethod
    def compile(cls, rows):
        gain = identify(rows)
        if not isfinite(gain) or abs(gain - 1) > .1:
            raise ValueError("model outside design")
        return cls(gain, tuple(plan(x, gain) for x in DOMAIN))


def run(skill, start=5, drift=1, compiled=True, permitted=True, limit=8):
    """Only the first move is disturbed. Simulates no real device action."""
    x, history, cost = start, [], 0
    for _ in range(limit):
        if not permitted or type(x) is not int or x not in DOMAIN:
            return "handoff", history, cost
        if x == 0:
            return "done", history, cost
        u = skill.policy[x-DOMAIN.start] if compiled else plan(x, skill.gain)
        cost += 1 if compiled else len(ACTIONS)
        prediction = x + skill.gain*u
        observed = x + u + (drift if not history else 0)
        history.append((x, u, prediction, observed))
        if (type(observed) is not int or observed not in DOMAIN
                or abs(observed-prediction) > skill.threshold):
            return "handoff", history, cost
        x = observed
    return ("done" if x == 0 else "timeout"), history, cost


def training():
    return [("a", 5, -2, 3), ("b", 2, -1, 1), ("c", -3, 2, -1)]


if __name__ == "__main__":
    skill = BodySkill.compile(training())
    print(skill)
    for drift in (0, 1, 3):
        for compiled in (False, True):
            print(drift, compiled, run(skill, drift=drift, compiled=compiled))


def benchmark(repeats=5, loops=200):
    """One batch includes 13 x 3 in-domain cases, with all online checks."""
    from statistics import median
    from timeit import repeat
    skill = BodySkill.compile(training())

    def batch(compiled):
        for x in DOMAIN:
            for d in (-1, 0, 1):
                run(skill, start=x, drift=d, compiled=compiled)

    def sample(f):
        return round(1.e6 * median(repeat(f, repeat=repeats, number=loops)) / loops, 2)
    return (sample(lambda: batch(False)), sample(lambda: batch(True)),
            sample(lambda: BodySkill.compile(training())))
