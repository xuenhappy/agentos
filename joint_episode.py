"""Chapter 131. Finite marked-event training and independent interval evaluation."""
from dataclasses import dataclass
from math import exp,expm1,log,fsum,isfinite
from collections import defaultdict
from heapq import heappush,heappop


@dataclass(frozen=True)
class Bin:
    seconds: float
    counts: tuple


def time_loss(log_rates, bins):
    """Piecewise constant conditional intensities. Count labels index exact times.
    No factorial term because these are labeled event times, not count masses."""
    if not log_rates or len(log_rates)!=len(bins):
        raise ValueError("bins")
    values=[]
    gradients=[]
    width=len(log_rates[0])
    for row,b in zip(log_rates,bins):
        if (not width or not len(row)==len(b.counts)==width or
                not isfinite(b.seconds) or b.seconds<=0 or
                any(type(n) is not int or n<0 for n in b.counts)):
            raise ValueError("observations")
        if not all(isfinite(v) and -700<=v<=700 for v in row):
            raise ValueError("log intensity out of demo range")
        g=[]
        for z,n in zip(row,b.counts):
            mass=exp(z)*b.seconds
            if not isfinite(mass):
                raise ValueError("intensity integral")
            values.append(mass-n*z)
            g.append(mass-n)
        gradients.append(tuple(g))
    return fsum(values),tuple(gradients)


def interval_loss(mass):
    if not isfinite(mass) or mass<=0:
        raise ValueError("positive integrated intensity required")
    return -log(-expm1(-mass))


def fit_shared(rows,steps=25,rate=.2):
    """Fit one log-rate per modality using only training rows."""
    if not rows or type(steps) is not int or steps<0 or not 0<rate<=1:
        raise ValueError("training settings")
    z=(0.,)*len(rows[0].counts)
    history=[]
    for i in range(steps+1):
        loss,grads=time_loss([z]*len(rows),rows)
        history.append(loss)
        if i<steps:
            z=tuple(a-rate*fsum(g[j] for g in grads) for j,a in enumerate(z))
    return tuple(exp(x) for x in z),history


def match(required,emissions):
    """Independent single-key requirements with half-open windows. One emission per need."""
    needs=defaultdict(list)
    events=defaultdict(list)
    for i,(key,a,b) in enumerate(required):
        if not isfinite(a) or not isfinite(b) or not a<b:
            raise ValueError("window")
        needs[key].append((a,b,i))
    for j,(key,t,valid) in enumerate(emissions):
        if type(valid) is not bool or not isfinite(t):
            raise ValueError("event")
        if valid:
            events[key].append((t,j))
    pairs=[]
    for key,intervals in needs.items():
        intervals.sort()
        idx=0
        heap=[]
        for t,j in sorted(events[key]):
            while idx<len(intervals) and intervals[idx][0]<=t:
                _,b,i=intervals[idx]
                heappush(heap,(b,i))
                idx+=1
            while heap and heap[0][0]<=t:
                heappop(heap)
            if heap:
                _,i=heappop(heap)
                pairs.append((i,j))
    return (pairs,len(pairs)/len(emissions) if emissions else None,
            len(pairs)/len(required) if required else None)


def speed_test(ticks,corrected=True):
    if type(ticks) is not int or ticks<=0:
        raise ValueError("tick count")
    a=-expm1(-(1/ticks if corrected else 1/10)/.5)
    x=0.
    for i in range(ticks):
        x+=a*(1-x)
    return x


if __name__=="__main__":
    rows=(Bin(1,(0,0)),Bin(2,(1,0)),Bin(1,(0,1)))
    z=tuple(tuple(log(x) for x in r) for r in ((.1,.2),(.5,.1),(.1,.8)))
    print(time_loss(z,rows),interval_loss(1))
    r,h=fit_shared(rows)
    print(r,h[0],h[-1])
    print(match([("go",1,5),("go",2,3),("say",1,4)],
                [("go",2,True),("go",4,True),("say",4,True),("go",3,False)]))
    for k in (5,10):
        print(k,speed_test(k),speed_test(k,False))
