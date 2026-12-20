"""Chapter 39. Admission in one fixed window of a directed working graph."""
from collections import deque
from dataclasses import dataclass
from math import isfinite, exp
import json

FIELDS = ("bytes", "routes", "ops", "transfer", "updates")


def natural(n):
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative integer")
    return n


@dataclass(frozen=True)
class Window:
    supply: tuple
    reserve: tuple

    def __post_init__(self):
        for row in (self.supply, self.reserve):
            if not isinstance(row, tuple) or len(row) != len(FIELDS):
                raise ValueError("one integer per resource")
            for value in row:
                natural(value)
        if any(m > w for m, w in zip(self.reserve, self.supply)):
            raise ValueError("unfunded reserve")

    def admit(self, demand):
        if len(demand) != len(FIELDS):
            raise ValueError("bad demand")
        slack = [w - m - natural(c)
                 for c, w, m in zip(demand, self.supply, self.reserve)]
        return {"slack": slack, "excess": [k for k, r in zip(FIELDS, slack) if r < 0]}


def affected(n, arcs, seeds, radius):
    """Unique state invalidations, including roots, through at most radius arcs."""
    natural(n)
    natural(radius)
    adjacency = [set() for _ in range(n)]
    count = 0
    for u, v in arcs:
        if natural(u) >= n or natural(v) >= n or u == v or v in adjacency[u]:
            raise ValueError("expected simple directed graph")
        adjacency[u].add(v)
        count += 1
    seen = set()
    work = deque()
    for s in seeds:
        if natural(s) >= n:
            raise ValueError("bad source")
        if s not in seen:
            seen.add(s)
            work.append((s, 0))
    while work:
        u, depth = work.popleft()
        if depth >= radius:
            continue
        for v in adjacency[u]:
            if v not in seen:
                seen.add(v)
                work.append((v, depth + 1))
    return count, seen


def assess(window, n, arcs, seeds, radius):
    m, changed = affected(n, arcs, seeds, radius)
    r = len(changed)
    demand = [8*n + 2*m, m, 2*n + m + 3*r, 4*r, r]
    return {"nodes": n, "arcs": m, "dirty": r, "demand": demand,
            **window.admit(demand)}


def balanced_bound(window, max_n, dense):
    """Largest admissible n for a chain or a complete forward DAG, all dirty."""
    natural(max_n)
    lo, hi = 0, max_n+1
    while hi - lo > 1:
        n = (lo + hi)//2
        m = n*(n-1)//2 if dense else max(0, n-1)
        costs = [8*n + 2*m, m, 5*n + m, 4*n, n]
        if window.admit(costs)["excess"]:
            hi = n
        else:
            lo = n
    return lo


def coherence(violations, four_scores, hard_ok):
    """No averaging away missing tests or hard failures."""
    if len(four_scores) != 4 or type(hard_ok) is not bool:
        raise ValueError("expected four scores and a hard verdict")
    if not hard_ok:
        return 0.0
    if any(x is None for x in (*violations, *four_scores)):
        return None
    if any(not isfinite(x) or x < 0 for x in violations):
        raise ValueError("bad violation")
    if any(not isfinite(x) or not 0 <= x <= 1 for x in four_scores):
        raise ValueError("bad score")
    return min(exp(-sum(violations)), *four_scores)


def demo():
    w = Window((640, 160, 480, 128, 32), (40, 10, 30, 8, 2))
    n = 40
    graphs = {"chain": [(i, i+1) for i in range(n-1)],
              "star": [(0, i) for i in range(1, n)],
              "dense": [(i, j) for i in range(n) for j in range(i+1, n)]}
    return {"fields": list(FIELDS), "supply": list(w.supply),
            "reserve": list(w.reserve),
            "probe": {key: assess(w, n, g, [0], 2) for key, g in graphs.items()},
            "all_dirty_limits": [balanced_bound(w, n, d) for d in (False, True)]}


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
