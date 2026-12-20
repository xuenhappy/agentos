"""Chapter 62. Deterministic illustrative replay, no device I/O or storage writes."""
from dataclasses import dataclass
from math import isfinite
from functional_recovery import Sample, evaluate


@dataclass
class Regulator:
    enter: float=.70
    leave: float=.40
    dwell: int=3
    limited: bool=False
    last_change: int | None=None
    last_tick: int=-1

    def __post_init__(self):
        if not 0<=self.leave<self.enter<=1 or type(self.dwell) is not int or self.dwell<0:
            raise ValueError("hysteresis settings")

    def update(self,tick,pressure,urgent=False):
        if (type(tick) is not int or tick<=self.last_tick or type(urgent) is not bool
                or not 0<=pressure<=1):
            raise ValueError("bad observation")
        self.last_tick=tick
        wanted=urgent or (pressure>self.leave if self.limited else pressure>=self.enter)
        if wanted!=self.limited and (urgent or self.last_change is None or
                                      tick-self.last_change>=self.dwell):
            self.limited=wanted
            self.last_change=tick
        return self.limited


def replay(staged, capacity, work=(4,2,6)):
    """Three queues for core, query, speculative consolidation. No write is
    published before all prerequisites are validated. One unit per slot."""
    if (type(staged) is not bool or len(work)!=3 or
            not all(type(x) is int and x>0 for x in work)):
        raise ValueError("bad work")
    remaining=list(work)
    samples=[]
    trace=[]
    for tick,slots in enumerate(capacity):
        if type(slots) is not int or slots<0:
            raise ValueError("invalid service")
        active=[i for i,v in enumerate(remaining) if v]
        if staged:
            active=active[:1]
        used=0
        while used<slots and active:
            for i in active:
                if used>=slots:
                    break
                remaining[i]-=1
                used+=1
            active=[i for i in active if remaining[i]]
        ready=remaining[0]==0
        quality=.90 if ready and remaining[1]==0 else (.65 if ready else .25)
        samples.append(Sample((quality,),(.9,),(.9,),used,used,True,tick))
        trace.append((tuple(remaining),quality,used))
    return trace,evaluate(samples,2,due=3)


def contrast(j00,j10,j01,j11):
    if not all(isfinite(x) for x in (j00,j10,j01,j11)):
        raise ValueError("incomplete block")
    return (j11-j10)-(j01-j00)


if __name__=="__main__":
    pressure=(.52,.70,.49,.39,.48,.40,.55,.49,.38,.3)
    g=Regulator()
    print([int(g.update(i,p,i==6)) for i,p in enumerate(pressure)])
    for staged in (False,True):
        print(staged,replay(staged,(3,3,2,1,3,3,3,3)))
    print(contrast(40,53,48,68))
