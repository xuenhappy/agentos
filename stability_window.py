"""Chapter 59. Constant integer delay, residual bound and finite-horizon statistics."""
from math import isfinite, pi, sin
from dataclasses import dataclass


def first_crossing(delay):
    if type(delay) is not int or delay<0:
        raise ValueError("delay")
    return 2*sin(pi/(4*delay+2))


@dataclass(frozen=True)
class Metrics:
    peak:float
    reverse:float
    entry:int|None
    dwell_start:int|None
    settling:int|None
    fraction:float
    flips:int


def run(gain, delay, steps=80, bound=None, initial=1.):
    first_crossing(delay)
    if (not isfinite(gain) or gain<0 or not isfinite(initial) or
            type(steps) is not int or steps<1):
        raise ValueError("parameters")
    if bound is not None and (not isfinite(bound) or bound<=0 or abs(initial)>bound):
        raise ValueError("bound")
    trace=[initial]
    clipped=0
    for k in range(steps):
        y=trace[-1]-gain*trace[max(0,k-delay)]
        if not isfinite(y):
            raise ArithmeticError("overflow")
        if bound is not None and abs(y)>bound:
            clipped+=1
            y=max(-bound,min(y,bound))
        trace.append(y)
    return trace,clipped


def summarize(trace,clipped=0,tol=.05,dwell=5,bound=None):
    n=len(trace)
    if (n<2 or not all(map(isfinite,trace)) or not isfinite(tol) or tol<0
            or type(dwell) is not int or dwell<1 or not 0<=clipped<n):
        raise ValueError("metric")
    if bound is not None and (not isfinite(bound) or bound<=0 or
                              any(abs(x)>bound for x in trace)):
        raise ValueError("trace outside boundary")
    entry=held=None
    last=None
    width=flips=boundary=0
    s=1 if trace[0]>=0 else -1
    for i,x in enumerate(trace):
        if bound is not None and i and abs(x)==bound:
            boundary+=1
        if abs(x)<=tol:
            width+=1
            if entry is None:
                entry=i
            if width==dwell and held is None:
                held=i+1-dwell
        else:
            if last is not None and (x>0)!=last:
                flips+=1
            last=x>0
            width=0
    return Metrics(max(map(abs,trace)),max(0.,max(-x*s-tol for x in trace)),
                   entry,held,n-width if width>=dwell else None,
                   boundary/(n-1) if bound is not None else clipped/(n-1),flips)


if __name__=='__main__':
    for d in range(5):
        print("critical",d,round(first_crossing(d),6))
    for d,g in ((0,1.1),(1,1.1),(1,.7),(2,.7),(2,.4),(4,.4)):
        for b in (None,1.):
            xs,c=run(g,d,bound=b)
            print(d,g,b,c,summarize(xs,c,bound=b))
