"""Chapter 58. Closed toy model for underuse and bounded reactivation."""
from dataclasses import dataclass
from math import exp,expm1,isfinite
from random import Random


def strength(m, decay, drive, dt):
    if not all(map(isfinite,(m,decay,drive,dt))) or min(m,decay,drive,dt)<0:
        raise ValueError("nonnegative finite parameters")
    if decay==0:
        return m+drive*dt
    return m*exp(-decay*dt)+drive*(-expm1(-decay*dt)/decay)


def retain(stream, cap, seed=1):
    """stream of unique episode id, exception flag. Never evict exceptions here."""
    if type(cap) is not int or cap<0:
        raise ValueError("reservoir size")
    rng=Random(seed)
    n=0
    sample=[]
    exceptions=[]
    for event,exception in stream:
        if exception:
            exceptions.append(event)
            continue
        n+=1
        if n<=cap:
            sample.append(event)
        else:
            j=rng.randrange(n)
            if j<cap:
                sample[j]=event
    return sample,exceptions


@dataclass(frozen=True)
class Window:
    index:int
    flux:float
    boredom:float
    fatigue:float
    action:str
    memory:float


def run(external,gain=1.,fatigue=0.,approved=True):
    """Reactivation in i contributes to measured flux in i+1. Unit-step model."""
    if not isfinite(gain) or gain<0 or not 0<=fatigue<=1:
        raise ValueError("settings")
    b=0.
    m=1.
    prev=0
    for i,x in enumerate(external):
        if not isfinite(x) or x<0:
            raise ValueError("flux")
        j=x+prev
        b+=(-expm1(-.25))*(max(0.,1-j/.5)-b)
        fatigue+=(-expm1(-.125))*(min(1.,j)-fatigue)
        if fatigue>=.55:
            action="rest"
        elif gain*b>=.55 and approved:
            action="replay"
        else:
            action="wait"
        prev=int(action=="replay")
        m=strength(m,.1,.2*prev,1.)
        yield Window(i,j,b,fatigue,action,m)


if __name__=='__main__':
    for g in (0,.5,1,2,4):
        rows=list(run([0.]*40,g))
        print(g,sum(r.action=="replay" for r in rows),
              sum(r.action=="rest" for r in rows),round(rows[-1].memory,5),
              round(max(r.fatigue for r in rows),5))
