"""Ch. 33. Synthetic one-foot contacts. Missing readings do not end a contact."""
from dataclasses import dataclass, asdict
from math import isfinite
import json


@dataclass(frozen=True)
class Point:
    tick: int
    force: float | None


@dataclass(frozen=True)
class Contact:
    key: str
    foot: str
    start: int
    end: int
    count: int
    missing: int
    mean: float
    peak: float
    peak_tick: int
    source: str = "observed"


def segment(points, foot, on=2, off=1):
    if not foot or not all(isfinite(x) for x in (on,off)) or not 0 <= off < on:
        raise ValueError("configuration")
    prev, start = None, None
    done = []
    for p in points:
        if (type(p.tick) is not int or p.tick<0 or (prev is not None and p.tick != prev+1)):
            raise ValueError("provide every tick, including missing data")
        prev = p.tick
        if p.force is None:
            if start is not None:
                missing += 1
            continue
        if not isfinite(p.force) or p.force < 0:
            raise ValueError("force")
        if start is None:
            if p.force < on:
                continue
            start, total, count, missing = p.tick, 0., 0, 0
            peak, peak_tick = p.force, p.tick
        if p.force <= off:
            done.append(Contact(f"{foot}:{start}", foot, start, p.tick,
                                count,missing,total/count,peak,peak_tick))
            start = None
        else:
            total, count = total+p.force, count+1
            if p.force > peak:
                peak, peak_tick = p.force,p.tick
    return done, start


def verdict(c, threshold=8):
    if not isfinite(threshold) or threshold<0:
        raise ValueError("threshold")
    if c.peak > threshold:
        return "exceeds"
    return "unknown" if c.missing else "within"


def estimate(events):
    unique = {}
    for c in events:
        if c.source != "observed":
            continue
        if unique.setdefault(c.key,c)!=c:
            raise ValueError("conflicting evidence")
    certain = [verdict(c) for c in unique.values() if verdict(c)!="unknown"]
    return dict(observed=len(unique), decidable=len(certain),
                exceed_fraction=certain.count("exceeds") / len(certain) if certain else None)


def run():
    samples = [Point(i,14 if i==47 else 4) for i in range(100)]+[Point(100,0)]
    cases = {}
    for name, drop in (("full",-1),("missing_peak",47),("missing_other",80)):
        c = segment([Point(p.tick,None) if p.tick == drop else p for p in samples],"L")[0][0]
        cases[name] = dict(record=asdict(c),verdict=verdict(c))
    return cases


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
