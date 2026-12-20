"""Chapters 6 and 7. Numerical illustrations and a deterministic review controller."""
import json
from dataclasses import dataclass
from math import expm1, sin, cos, pi, isfinite, log
from statistics import fmean

def propagated_error(lipschitz, delta, count, initial=0.0):
    if type(count) is not int or count < 0 or any(not isfinite(v) or v < 0 for v in (lipschitz,delta,initial)):
        raise ValueError("invalid error bound")
    for _ in range(count):
        initial = initial*lipschitz + delta
    return initial

def worst_tracking(k, speed, disturbance, time, initial=0.0):
    if k <= 0 or any(not isfinite(v) or v < 0 for v in (k,speed,disturbance,time,initial)):
        raise ValueError("invalid tracking bound")
    decay = -expm1(-k*time)
    return (1-decay)*initial+decay*(speed+disturbance)/k

def path(t):
    if not 0 <= t <= 4:
        raise ValueError("time outside example")
    u=max(0.,t-3)
    c=(t,.18*t+.42*u*u,.18*t+.27*u)
    m=(t,c[1]+.21*sin(2*pi*t),c[2]+.13*cos(2*pi*t))
    a=.05+.18*max(0.,1-t/2)
    return c,m,(t,m[1]+a*sin(16*pi*t),m[2]+a*cos(16*pi*t))

def sampled_crossings(values, radius):
    if not isfinite(radius) or radius<0:
        raise ValueError("invalid radius")
    count=0
    prior=None
    for v in values:
        if not isfinite(v):
            raise ValueError("missing data")
        outside=abs(v)>radius
        count+=int(prior is False and outside)
        prior=outside
    return count

@dataclass
class Review:
    width: int = 5
    limit: float = 1.0
    mode: str = 'local'
    high: int = 0
    low: int = 0
    version: int = 0

    def __post_init__(self):
        if type(self.width) is not int or self.width<1 or self.limit<=0 or not isfinite(self.limit):
            raise ValueError("invalid window")

    def step(self,window,decision=None,emergency=False):
        """One disjoint window per call. External verdicts are inputs, never inferred."""
        if (emergency or len(window)!=self.width or
            any(not isinstance(x,(int,float)) or not isfinite(x) or abs(x)>self.limit for x in window)):
            self.mode='escalated'
            self.high=self.low=0
            return self.mode,self.version
        allowed={'local':(), 'escalated':('learn','resume'),
                 'learning':('pass','reject'), 'recovery':()}
        if decision is not None and decision not in allowed[self.mode]:
            raise ValueError('unexpected decision for current mode')
        value=abs(fmean(window))
        self.high=self.high+1 if value>=.4 else 0
        self.low=self.low+1 if value<=.2 else 0
        before=self.mode
        if before=='local' and self.high>=2:
            self.mode='escalated'
        elif before=='escalated' and decision:
            self.mode='learning' if decision=='learn' else 'recovery'
        elif before=='learning' and decision:
            self.version+=int(decision=='pass')
            self.mode='recovery'
        elif before=='recovery':
            if self.high:
                self.mode='escalated'
            elif self.low>=3:
                self.mode='local'
        if self.mode!=before:
            self.high=self.low=0
        return self.mode,self.version

def demo():
    control=Review()
    trail=[]
    for v,d in [(.6,None),(.6,None),(.5,'learn'),(.1,'pass'),(.1,None),(.1,None),(.1,None)]:
        trail.append(control.step([v]*5,d))
    return dict(error10=[round(propagated_error(l,.01,10),8) for l in (.8,1,1.2)],
                hit_time=log(5)/2,path=[round(x,6) for x in path(2.25)[2]],history=trail)
if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
