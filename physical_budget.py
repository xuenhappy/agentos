"""Ch.139. Paper models only. No measured latencies or actuator connections."""
from collections import deque
from dataclasses import dataclass
from math import fsum,isfinite


@dataclass(frozen=True)
class Job:
    name:str
    cost:int
    period:int
    deadline:int
    block:int=0


def response(jobs,max_steps=10000):
    """One preemptible processor, strict priority order, constrained deadlines.
    No suspension, release jitter or overhead beyond supplied bounds.
    Returns first failed bound and stops; earlier jobs must meet deadlines.
    """
    if type(max_steps) is not int or max_steps<=0:
        raise ValueError("iterations")
    out={}
    for i,j in enumerate(jobs):
        if (not j.name or j.name in out
                or not all(type(x) is int for x in (j.cost,j.period,j.deadline,j.block))
                or not 0<j.deadline<=j.period or j.cost<=0 or j.block<0):
            raise ValueError("task")
        base=j.cost+j.block
        r=base
        for _ in range(max_steps):
            if r>j.deadline:
                out[j.name]=(r,"reject")
                return out
            nxt=base+sum(((r+h.period-1)//h.period)*h.cost for h in jobs[:i])
            if nxt==r:
                out[j.name]=(r,"pass")
                break
            r=nxt
        else:
            raise RuntimeError("inconclusive")
    return out


def describe(samples,deadline):
    if (not samples or not isfinite(deadline) or deadline<=0
            or not all(isfinite(v) and v>=0 for v in samples)):
        raise ValueError("latency")
    seq=sorted(samples)
    n=len(seq)
    return (fsum(seq)/n,seq[(n-1)//2],seq[(99*n+99)//100-1],seq[-1],
            seq[-1]-seq[0],sum(v>deadline for v in seq)/n)


class Adapt:
    """One scalar with projected steps and sliding path-length limit."""
    def __init__(self):
        self.theta=1.
        self.step=0
        self.used=deque(maxlen=3)

    def update(self,u,y,permit=True):
        if not all(isfinite(x) and abs(x)<=10 for x in (u,y)):
            raise ValueError("input")
        residual=y-self.theta*u
        budget=min(.08,max(0.,.15-fsum(self.used)))
        proposal=.5*u*residual if permit is True else 0.
        bounded=max(-budget,min(budget,proposal))
        new=min(1.2,max(.8,self.theta+bounded))
        self.used.append(abs(new-self.theta))
        self.theta=new
        self.step+=1
        return self.theta,residual


BASE=(Job("protection",40,250,150),Job("loop",180,500,400),Job("predict",300,1000,950))
if __name__=="__main__":
    print(response(BASE))
    print(response((BASE[0],Job("loop",180,500,400,170),BASE[2])))
    print(describe([100]*999+[1100],400))
    a=Adapt()
    print([a.update(1,1.4) for _ in range(6)])
