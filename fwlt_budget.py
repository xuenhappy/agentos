"""Chapter 50. Known finite policy menu and preemptible, independent integer jobs."""
from fractions import Fraction
from heapq import heappush, heappop


def vectors(rows):
    rows = list(map(tuple, rows))
    if any(not row or len(row) != len(rows[0]) or any(type(v) is not int or v < 0
           for v in row) for row in rows):
        raise ValueError("nonnegative integer vectors of the same dimension required")
    return rows


def below(a, b):
    return all(x <= y for x, y in zip(a, b, strict=True))


def frontier(rows):
    costs = set(vectors(rows))
    return sorted(a for a in costs if not any(b != a and below(b, a) for b in costs))


def scale(rows, base, axes):
    """Infimum for positive scale on a finite union of closed upper orthants."""
    base, *costs = vectors([base, *rows])
    axes = set(axes)
    if not axes <= set(range(len(base))):
        raise ValueError("unknown axis")
    best = None
    for row in costs:
        ratios = [Fraction(0)]
        for i, (x, b) in enumerate(zip(row, base)):
            if i not in axes or b == 0:
                if x > b:
                    break
            else:
                ratios.append(Fraction(x, b))
        else:
            value = max(ratios)
            best = value if best is None else min(best, value)
    return best


def serve(capacities, jobs):
    """Returns (first missed deadline or None, tuple of allocations).
    capacities[t] applies on [t,t+1); jobs=(release, deadline, units).
    """
    caps = tuple(capacities)
    if any(type(c) is not int or c < 0 for c in caps):
        raise ValueError("capacity")
    ready = [[] for _ in caps]
    for i, (release, deadline, units) in enumerate(jobs):
        if (any(type(x) is not int for x in (release, deadline, units))
                or not 0 <= release < deadline <= len(caps) or units <= 0):
            raise ValueError("job")
        ready[release].append((deadline, i, units))
    active, work = [], []
    for t, amount in enumerate(caps):
        for job in ready[t]:
            heappush(active, job)
        while amount and active:
            end, key, left = heappop(active)
            n = min(amount, left)
            work.append((t, key, n))
            amount -= n
            if n < left:
                heappush(active, (end, key, left - n))
        if active and active[0][0] <= t + 1:
            return active[0][0], tuple(work)
    return None, tuple(work)


if __name__ == '__main__':
    costs = [(2, 8), (4, 4), (8, 2), (5, 6)]
    print(frontier(costs), frontier(costs + [(3, 3)]))
    print([str(scale(costs, (3, 3), axes)) for axes in [{0}, {1}, {0, 1}]])
    for caps in [(4, 2, 1, 1), (1, 1, 2, 4)]:
        for job in [(0, 2, 5), (1, 2, 5)]:
            print(caps, job, serve(caps, [job]))
