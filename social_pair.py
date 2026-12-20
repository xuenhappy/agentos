"""Chapter 57. Abstract, trusted input facts, no real credentials or actuators."""
from dataclasses import dataclass
from math import exp, expm1, fsum, isfinite, log1p


def _unit(*values):
    if not all(0<=x<=1 for x in values):
        raise ValueError("unit interval")


@dataclass(frozen=True)
class Grant:
    subject:str
    target:str
    actions:frozenset
    start:int
    end:int


@dataclass(frozen=True)
class Order:
    subject:str
    target:str
    action:str
    identified:bool
    risk:float


def decide(orders, grants, now, cap=.7):
    """One target per group. Accept a candidate for review only."""
    _unit(cap)
    if type(now) is not int:
        raise ValueError("clock")
    valid=set()
    for g in grants:
        if not g.subject or not g.target or not g.start<g.end:
            raise ValueError("grant")
        if g.start<=now<g.end:
            valid.update((g.subject,g.target,a) for a in g.actions)
    log=[]
    acceptable=set()
    target=None
    for o in orders:
        _unit(o.risk)
        if target is not None and o.target!=target:
            raise ValueError("group by resource")
        target=o.target
        if o.action not in {"open","close"}:
            why="unknown"
        elif o.identified is not True:
            why="unresolved"
        elif (o.subject,o.target,o.action) not in valid:
            why="no_grant"
        elif o.risk>=cap:
            why="risk"
        else:
            why="eligible"
            acceptable.add(o.action)
        log.append(why)
    return (("hold" if not acceptable else "clarify" if len(acceptable)>1
             else next(iter(acceptable))),tuple(log))


@dataclass(frozen=True)
class History:
    positive:int=0
    negative:int=0

    def update(self,outcome):
        if type(outcome) is not bool:
            raise ValueError("need adjudicated outcome")
        return History(self.positive+int(outcome),self.negative+int(not outcome))

    def trust(self,boot=.8,n0=4):
        _unit(boot)
        if not isfinite(n0) or n0<=0 or min(self.positive,self.negative)<0:
            raise ValueError("prior")
        n=self.positive+self.negative
        w=exp(-n/n0)
        return w*boot+(1-w)*(1+self.positive)/(2+n)


def pressure(z, attempt, dt, tau):
    _unit(z,attempt)
    if not isfinite(dt) or not isfinite(tau) or dt<0 or tau<=0:
        raise ValueError("time")
    return z-expm1(-dt/tau)*(attempt-z)


def vigilance(values):
    """Smooth maximum-like score, not a probability of independent hazards."""
    values=tuple(values)
    _unit(*values)
    if not values:
        return None
    if 1 in values:
        return 1.
    return -expm1(fsum(log1p(-x) for x in values))


if __name__=='__main__':
    grants=[Grant("A","gate",frozenset(["open"]),0,20),
            Grant("B","gate",frozenset(["close"]),0,10)]
    orders=[Order("A","gate","open",True,.15),Order("B","gate","close",True,.1)]
    for now in (9,10,20):
        print(now,decide(orders,grants,now))
    for h in (History(),History(3,1),History(9,1),History(1,9)):
        print(h,round(h.trust(),6))
    print(vigilance([.9,.1,.1,.1,.1]))
