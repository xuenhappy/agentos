"""Chapter 13. First half crossing of one fixed version on a discrete grid.

A row is (successful trials, eligible trials), or None for an unobserved age.
No inference about unobserved continuous times or statistical uncertainty.
"""
from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import Iterable, Optional, Tuple

Row = Optional[Tuple[int, int]]


@dataclass(frozen=True)
class Witness:
    horizon: int
    half_status: str
    earliest_possible: Optional[int]
    first_observed: Optional[int]
    through_status: str
    first_failure_observed: Optional[int]
    first_missing: Optional[int]


def scan(rows: Iterable[Row], alpha: Fraction) -> Witness:
    """Check relative first crossing and absolute through at rational precision."""
    if not isinstance(alpha, Fraction) or not 0 < alpha <= 1:
        raise ValueError("use an exact rational alpha in (0, 1]")
    missing = hit = fail = initial = None
    i = -1
    for i, row in enumerate(rows):
        if row is None:
            if missing is None:
                missing = i
            continue
        k, n = row
        if type(k) is not int or type(n) is not int or not (0 <= k <= n and n > 0):
            raise ValueError(f"invalid counts at {i}")
        if i == 0:
            initial = k, n
        if fail is None and k * alpha.denominator < n * alpha.numerator:
            fail = i
        if hit is None and initial and initial[0] and 2*k*initial[1] <= initial[0]*n:
            hit = i
    if i < 0:
        raise ValueError("the grid must contain age zero")
    through = "fail" if fail is not None else "unknown" if missing is not None else "pass"
    if initial is None:
        status, lo = "unknown_initial", None
    elif not initial[0]:
        status, lo = "undefined", None
    elif hit is not None and (missing is None or missing > hit):
        status, lo = "exact", hit
    elif hit is not None:
        status, lo = "interval", missing
    elif missing is not None:
        status, lo = "incomplete", missing
    else:
        status, lo = "right_censored", i + 1
    return Witness(i, status, lo, hit, through, fail, missing)


def examples():
    for points in ([10, 6, 9], [10, 8, None, 4, 7], [9, 5, 4], [10, 8, 8]):
        rows = [None if s is None else (s, 10) for s in points]
        alpha = Fraction(4, 5)
        yield dict(rows=rows, alpha=str(alpha), result=asdict(scan(rows, alpha)))


if __name__ == "__main__":
    import json
    print(json.dumps(list(examples()), indent=2))
