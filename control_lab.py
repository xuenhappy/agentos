"""Chapters 161 and 162. Time integration, coupling, feasible search and delay."""
from math import acos, exp, expm1, fsum, isfinite, log, sqrt
import json

def _check(*args):
    if any(not isfinite(x) for x in args):
        raise ValueError("finite signals only")

def step(a, target, dt, tau):
    _check(a,target,dt,tau)
    if not 0<=a<=1 or not 0<=target<=1 or dt<0 or tau<=0:
        raise ValueError("invalid sample")
    return a-expm1(-dt/tau)*(target-a)

def pulse(n,half=2):
    if type(n) is not int or n<0:
        raise ValueError("invalid number of pulses")
    a=.1
    values=[a]
    for _ in range(n):
        for target in (.9,.1):
            a=step(a,target,2,half/log(2))
            values.append(a)
    return values

def risk(base,trust,k=.5):
    _check(base,trust,k)
    if not all(0<=x<=1 for x in (base,trust,k)):
        raise ValueError("invalid risk or trust")
    return base+(1-base)*k*(1-trust)

def temperature(v,t):
    v=tuple(v)
    _check(t,*v)
    if t<0 or not v:
        raise ValueError("invalid candidate set or temperature")
    m=min(v)
    w=[(float(x==m) if t==0 else exp(-(x-m)/t)) for x in v]
    z=fsum(w)
    return [x/z for x in w]

def entropy(probs):
    return -fsum(p*log(p) for p in probs if p>0)

def first_delay(a,m):
    _check(a,m)
    if a<=0 or m<0:
        raise ValueError("requires a positive leak and non-negative feedback")
    if m<=a:
        return None
    return acos(-a/m)/sqrt((m-a)*(m+a))

def depth_options(branch,maxdepth,ms,submit,deadline,cap):
    """Full trees. Count root and all children. Serial cost and full retention."""
    if any(type(n) is not int or n<0 for n in (branch,maxdepth,ms,submit,deadline,cap)):
        raise ValueError("use nonnegative integers")
    nodes=0
    layer=1
    for d in range(maxdepth+1):
        nodes+=layer
        cost=ms*nodes+submit
        if cost>deadline or nodes>cap:
            break
        yield d,nodes,cost
        layer*=branch

def plan(utility, *, branch=3, ms=2, submit=20, deadline=150, cap=100, required=0):
    # utility[d] is a benefit in the same units as the measured cost.
    utility=tuple(utility)
    _check(*utility)
    if not utility or type(required) is not int or required<0:
        raise ValueError("missing utility or invalid minimum depth")
    legal=depth_options(branch,len(utility)-1,ms,submit,deadline,cap)
    return max((dict(depth=d, nodes=n, time=t, net=utility[d]-t)
                for d,n,t in legal if d>=required),
               key=lambda item:item['net'], default=None)

def demo():
    return dict(pulses=pulse(3),risk=[risk(r,t) for r in (.2,.8) for t in (.9,.1)],
                probabilities=temperature([0,1,2],1),delay=first_delay(1,2),
                depths=list(depth_options(3,4,2,20,300,121)),
                chosen=plan([0,40,52,150,300],cap=121))
if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
