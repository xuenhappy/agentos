"""Chapter 53. Offline exercise for an independently bounded control vector."""
from math import exp, fsum, isfinite, log
from dataclasses import dataclass


def softmax(logits, temperature):
    logits = tuple(logits)
    if not logits or not all(map(isfinite, (*logits, temperature))) or temperature <= 0:
        raise ValueError("temperature or empty candidates")
    m = max(logits)
    w = [exp((x-m)/temperature) for x in logits]
    total = fsum(w)
    return tuple(x/total for x in w)


def revise(last, requested, rate, dt, low, high):
    if not all(map(isfinite, (last,requested,rate,dt,low,high))) or rate < 0 or dt < 0:
        raise ValueError("nonfinite signal or negative duration/rate")
    if low > high:
        raise LookupError("empty hard interval")
    change = rate*dt
    if not isfinite(change):
        raise ValueError("change overflow")
    left, right = max(low,last-change), min(high,last+change)
    if left > right:
        return min(high, max(low, last)), "hard_override"
    result = max(left, min(requested,right))
    return result, "pass" if result == requested else "limited"


def project_activity(raw, cap):
    """Project onto [0,1]^n intersect sum <= cap, bisection."""
    raw = tuple(raw)
    if cap < 0 or not isfinite(cap) or any(not isfinite(x) for x in raw):
        raise ValueError("activation limits")
    def clip(b):
        return tuple(max(0.,min(1.,x-b)) for x in raw)
    if fsum(clip(0)) <= cap:
        return clip(0)
    left, right = 0., max(raw)
    for _ in range(60):
        m = left + (right-left)*.5
        if fsum(clip(m)) > cap:
            left = m
        else:
            right = m
    return clip(right)


@dataclass(frozen=True)
class Reading:
    uncertainty: float
    novelty: float
    residual: float
    progress: float
    risk: float
    pressure: float
    affect: float


def suggest(r):
    if any(not 0 <= v <= 1 for v in vars(r).values()):
        raise ValueError("normalized input")
    t = .5+.4*r.uncertainty+.3*r.novelty+.5*r.residual-.4*r.progress+.2*r.affect
    d = 2+3*r.risk+2*r.uncertainty-2*r.pressure
    return t,d


if __name__ == "__main__":
    for t in (.5,1,2):
        p=softmax((2,1,0), t)
        print(t, p, -fsum(x*log(x) for x in p if x))
    print(project_activity((.95,.8,.35), 1.5))
    t,d=suggest(Reading(.5,.2,.8,.5,.8,.4,.2))
    print(t,d,revise(.7,t,.1,1,.2,1.4),revise(.7,t,.1,1,.2,.45))
