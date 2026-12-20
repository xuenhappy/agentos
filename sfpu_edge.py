"""Chapter 135. One capability and two spatial coordinates, common clock in ticks.
Enrollment and permissions are inputs from a trusted local configuration.
"""
from dataclasses import dataclass,replace
from math import isfinite, fsum


def nat(v):
    return type(v) is int and 0<=v<2**63


def scalar(v):
    return type(v) in (int,float) and -1e6<=v<=1e6 and isfinite(v)


@dataclass(frozen=True)
class Frame:
    origin:str
    generation:int
    seq:int
    birth:int
    end:int
    hops:int
    epoch:int
    x:float
    z:float
    variance:float

    def relay(self):
        return replace(self,hops=self.hops-1) if self.hops>0 else None


@dataclass(frozen=True)
class Target:
    epoch:int
    start:int
    end:int
    x:float
    y:float
    demand:float


@dataclass(frozen=True)
class Surface:
    xy:tuple
    dz:float
    cost:float
    variance:float
    confidence:float
    summary:tuple
    expiry:int


class Edge:
    def __init__(self,owner,roster,target):
        if (not owner or not roster or owner in roster
                or not all(nat(i) for i in roster.values())
                or not all(nat(i) for i in (target.start,target.end,target.epoch))
                or target.start>=target.end or not scalar(target.x) or not scalar(target.y)
                or not scalar(target.demand) or target.demand<0):
            raise ValueError("configuration")
        self.owner=owner
        self.roster=dict(roster)
        self.target=target
        self.live={}
        self.high={}
        self.now=0

    def tick(self,t):
        if not nat(t) or t<self.now:
            raise ValueError("time")
        self.now=t

    def receive(self,f,t):
        self.tick(t)
        if f.origin==self.owner:
            return "echo"
        if (not all(nat(v) for v in (f.generation,f.seq,f.birth,f.end,f.hops,f.epoch))
                or f.hops>3 or not all(scalar(v) for v in (f.x,f.z,f.variance))
                or min(f.z,f.variance)<0):
            return "invalid"
        if self.roster.get(f.origin)!=f.generation:
            return "unknown"
        if f.epoch!=self.target.epoch:
            return "version"
        if not f.birth<=t<f.end<=f.birth+4:
            return "expired"
        if f.seq<=self.high.get(f.origin,-1):
            return "old"
        self.live[f.origin]=f
        self.high[f.origin]=f.seq
        return "accepted"

    def sense(self,t,x,y,z):
        self.tick(t)
        if not all(scalar(v) for v in (x,y,z)) or z<0:
            raise ValueError("body state")
        p=self.target
        if not p.start<=t<p.end:
            return None
        samples=[]
        for f in self.live.values():
            if f.end<=t:
                continue
            w=max(0.,1-abs(f.x-x)/2)*(1-(t-f.birth)/4)
            if w:
                samples.append((w,f))
        if not samples:
            return None
        mass=fsum(w for w,f in samples)
        mean=fsum(w*f.z for w,f in samples)/mass
        variance=fsum((w/mass)**2*f.variance for w,f in samples)
        spread=fsum(w*(f.z-mean)**2 for w,f in samples)/mass
        residual=max(0.,p.demand-mean-z)
        dx,dy=p.x-x,p.y-y
        return Surface((dx,dy),residual,.5*(dx*dx+dy*dy+residual**2),
                       variance,min(1.,mass)/(1+spread+variance),
                       (len(samples),mass,mean),min(p.end,min(f.end for w,f in samples)))


def reflex(event,authorized,valid,corroborated):
    """Symbolic requests only. Body safety controller owns the response."""
    if authorized is True and valid is True and corroborated is True:
        return {"collision":"request_stop","isolation":"request_isolate"}.get(event)
    return None


def demo():
    driver=Edge("A",{"B":1,"C":1},Target(7,0,10,.82,.13,1))
    report=Frame("B",1,20,0,4,2,7,0,.2,.04)
    print(driver.receive(report,0),driver.receive(report.relay(),0))
    print(driver.receive(replace(report,origin="C",x=1,z=.8,variance=.09),0))
    print(driver.sense(0,0,0,.3),driver.sense(4,0,0,.3))


if __name__=="__main__":
    demo()
