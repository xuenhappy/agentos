"""Synthetic paired blocks for chapter 36. Only proposes a review, never assigns rights."""
from dataclasses import dataclass
from math import exp, isfinite
from statistics import fmean


def preference(familiar, training, omega, allowed=True):
    if not all(isfinite(v) for v in (familiar, training, omega)) or not 0 <= omega <= 1:
        raise ValueError("bad utility or direction")
    if not allowed:
        return 0.
    scores = familiar, training + omega
    weights = [exp(2 * (x - max(scores))) for x in scores]
    return weights[1] / sum(weights)


@dataclass(frozen=True)
class Pair:
    site: str
    period: int
    source: str
    performance: float
    extra_cost: float
    instability: float
    protected: bool = True
    local_cause: bool = False
    identity_checked: bool = True

    def margin(self):
        return self.performance - self.extra_cost - self.instability


def review(pairs, omega, sites=("east", "west"), periods=(1, 2, 3)):
    if not isfinite(omega) or not 0 <= omega <= 1:
        raise ValueError("bad direction")
    if len(set(sites)) < 2 or len(set(periods)) < 3:
        raise ValueError("insufficient review design")
    expected = {(s, t) for s in sites for t in periods}
    used, table = set(), {}
    for p in pairs:
        k = p.site, p.period
        if k not in expected or k in table or not p.source or p.source in used:
            raise ValueError("unexpected or dependent block")
        if not (-1 <= p.performance <= 1 and 0 <= p.extra_cost <= 1
                and 0 <= p.instability <= 1):
            raise ValueError("bad normalized metrics")
        used.add(p.source)
        table[k] = p
    if any(not p.protected for p in table.values()):
        return "veto", omega
    if table.keys() != expected:
        return "missing", omega
    if any(p.local_cause or not p.identity_checked for p in table.values()):
        return "lower-layer", omega
    if min(p.margin() for p in table.values()) <= 0:
        return "counterexample", omega
    scores = [p.margin() for p in table.values()]
    if fmean(scores) < .06:
        return "weak", omega
    return "proposal", min(1., omega + min(.02, .2 * fmean(scores)))


def fixture():
    return [Pair(s, t, s + str(t), service, .03, .01)
            for s, row in (("east", (.10, .12, .14)), ("west", (.09, .11, .16)))
            for t, service in enumerate(row, start=1)]


if __name__ == "__main__":
    from dataclasses import replace
    rows = fixture()
    for data in (rows[:1], rows, rows[:-1] + [replace(rows[-1], performance=.02)],
                 rows[:-1] + [replace(rows[-1], protected=False)]):
        print(*review(data, .5))
    for level in (0, .5, .516):
        print(level, round(preference(.7, .5, level), 5))
