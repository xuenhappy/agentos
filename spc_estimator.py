"""Chapter 52. Illustrative calibrated-data interfaces, no learned parameters."""
from dataclasses import dataclass
from math import exp, isfinite
from statistics import median


@dataclass(frozen=True)
class Baseline:
    group: str
    center: float
    width: float
    count: int


def fit(group, records, floor=1., minimum=5):
    """One channel. Records contain group, externally confirmed normal bit, reading."""
    if not group or type(minimum) is not int or minimum < 1 or not isfinite(floor) or floor <= 0:
        raise ValueError("baseline settings")
    data = [x for key, ok, x in records if key == group and ok is True]
    if len(data) < minimum:
        raise LookupError("insufficient normal history")
    if not all(map(isfinite, data)):
        raise ValueError("invalid history")
    m = median(data)
    w = max(floor, median(abs(x-m) for x in data))
    if not isfinite(w) or not isfinite(m):
        raise ValueError("non-finite scale")
    return Baseline(group, m, w, len(data))


def observe(ref, group, values, now, ttl, tau):
    """Values are ordered (observation_time, value or None) pairs for a fixed sample grid."""
    if group != ref.group or min(ttl,tau) <= 0 or not all(map(isfinite,(now,ttl,tau))):
        raise ValueError("context or clock")
    prev = -float("inf")
    good = []
    total = 0
    for t,x in values:
        if not isfinite(t) or not prev < t <= now:
            raise ValueError("non-causal grid")
        total += 1
        prev = t
        if x is not None:
            if not isfinite(x):
                raise ValueError("bad signal")
            good.append((t,x))
    if not good:
        return None, None, 0.
    age = now-good[-1][0]
    if age >= ttl:
        return None, age, 0.
    z = (median(x for _,x in good)-ref.center)/ref.width
    if not isfinite(z):
        raise ValueError("non-finite deviation")
    return z, age, len(good)/total*exp(-age/tau)


def bayes(prior, onset, stay, likelihood_high, likelihood_normal):
    if not all(0 <= x <= 1 for x in (prior, onset, stay, likelihood_high, likelihood_normal)):
        raise ValueError("probability")
    p = prior*stay+(1-prior)*onset
    weight = p*likelihood_high
    norm = weight + (1-p)*likelihood_normal
    if norm == 0:
        raise LookupError("evidence has zero model probability")
    return weight / norm


def calibration(rows, bins=2):
    if type(bins) is not int or bins < 1:
        raise ValueError("bin count")
    groups = [[0,0.,0] for _ in range(bins)]
    for p,y in rows:
        if not 0 <= p <= 1 or y not in (0,1):
            raise ValueError("prediction or event")
        g = groups[min(int(p*bins),bins-1)]
        g[0] += 1
        g[1] += p
        g[2] += y
    n = sum(g[0] for g in groups)
    if n == 0:
        raise LookupError("no verified events")
    return groups, sum(abs(a-b) for _,a,b in groups)/n


if __name__ == '__main__':
    ref = fit("A", [("A",True,x) for x in (3,4,4,5,6)])
    print(ref, observe(ref,"A",[(1,7),(2,8),(3,None)],3,3,2))
    print(bayes(.2,.1,.8,.82,.06))
    print(calibration([(.2,0)]*3+[(.8,1)]*4+[(.8,0)]*3))
