"""Exact finite action sufficiency after one bounded synchronous lookup."""
import json
from collections import defaultdict
from fractions import Fraction

ROUTES = ("A", "B", "C")
ALLOWED = (("A", "B"), ("B", "C"), ("A", "C"))
TIMES = (2, 2, 2)
THIRD = (0, 0, 1)
BLIND = (0, 0, 0)


def evaluate(allowed, readings, times, limit, lookup=0, compute=1):
    """Uniform states, three fixed actions. All durations are integer ticks."""
    n = len(allowed)
    if not n or len(readings) != n or len(times) != len(ROUTES):
        raise ValueError("empty or inconsistent domain")
    if any(type(t) != int or t < 0 for t in (*times, limit, lookup, compute)):
        raise ValueError("invalid duration")
    if any(type(x) != int for x in readings):
        raise ValueError("discrete observations required")
    if any(set(row) - set(ROUTES) for row in allowed):
        raise ValueError("unknown action")
    left = limit - lookup - compute
    partition = defaultdict(list)
    for i, z in enumerate(readings):
        partition[z].append(i)
    blocks = []
    hits = 0
    for z, states in partition.items():
        counts = [sum(route in allowed[i] and t <= left for i in states)
                  for route, t in zip(ROUTES, times)]
        common = [route for route, count in zip(ROUTES, counts)
                  if count == len(states)]
        hits += max(counts)
        blocks.append({"reading": z, "states": [i + 1 for i in states],
                       "counts": counts, "common": common,
                       "certified": common[0] if common else None})
    return {"remaining": left, "blocks": blocks,
            "uniform_upper_bound": str(Fraction(hits, n)),
            "sufficient": hits == n}


def example():
    cases = {"blind": (BLIND, 0), "work": (THIRD, 1),
             "episode": (THIRD, 2), "external": (THIRD, 3)}
    return {name: evaluate(ALLOWED, z, TIMES, 5, lookup)
            for name, (z, lookup) in cases.items()}


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))

