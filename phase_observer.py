"""Ch. 32. Relative organization metrics for aligned semantic graphs."""
import json
from math import exp, isfinite, fsum, expm1


def distance(a,b):
    if not a and not b:
        return None
    return len(a ^ b)/len(a | b)


def graph_metrics(frames, dt):
    if not isfinite(dt) or dt <= 0 or len(frames)<2:
        raise ValueError("interval")
    ds = [distance(a,b) for a,b in zip(frames,frames[1:])]
    ds = [d for d in ds if d is not None]
    if not ds:
        return None
    return dict(stability=1-fsum(ds)/len(ds), speed=fsum(ds)/(dt*len(ds)),
                pairs=len(ds))


def crossing(seq, dt=1):
    """First lag at or below exp(-1); denominator includes the full record energy."""
    if not isfinite(dt) or dt<=0 or not seq or not all(isfinite(x) for x in seq):
        raise ValueError("sample")
    mu = fsum(seq)/len(seq)
    d = [x-mu for x in seq]
    den = fsum(x*x for x in d)
    if den == 0:
        return None
    for lag in range(1,len(seq)):
        corr = fsum(d[i]*d[i+lag] for i in range(len(seq)-lag))/den
        if corr<=exp(-1):
            return lag*dt
    return None


def filter_path(seq, tau, dt=1):
    if not isfinite(dt) or dt<=0 or not isfinite(tau) or tau<=0:
        raise ValueError("time")
    k = -expm1(-dt/tau)
    z, out = 0., []
    for x in seq:
        if not isfinite(x):
            raise ValueError("input")
        z += k*(x-z)
        out.append(z)
    return out


def run():
    reports = {}
    for width in (1,4,16):
        frames = [{"fixed", f"branch{i//width%2}"} for i in range(64)]
        signal = [(i//width)%2 for i in range(64)]
        reports[width] = dict(**graph_metrics(frames,1), first=crossing(signal))
    seq = [1.]*4+[0.]*12
    steps = {}
    for tau in (1,4,16):
        y = filter_path(seq,tau)
        steps[tau] = [y[3],y[-1]]
    return dict(graphs=reports, pulse=steps)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
