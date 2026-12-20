"""Chapter 136. Serialized authority for one exclusive post and scalar chart audit."""
from dataclasses import dataclass
from math import isfinite


def tick(x):
    return type(x) is int and 0<=x<2**63


@dataclass(frozen=True)
class Lease:
    owner:str
    term:int
    begin:int
    end:int


class Slot:
    def __init__(self,duration=3):
        if not tick(duration) or not duration:
            raise ValueError("duration")
        self.now=self.term=0
        self.duration=duration
        self.live=None
        self.log=[]

    def advance(self,t):
        if not tick(t) or t<self.now:
            raise ValueError("time")
        self.now=t
        if self.live and self.live.end<=t:
            self.log.append(("expired",self.live.end,self.live))
            self.live=None

    def grant(self,t,bids):
        """bids contains only authorized, locally accepted offers for this round.
        Returns the new grant or None. Callers may read .live separately."""
        self.advance(t)
        if self.live or not bids:
            return None
        if (not all(type(i) is str and i and tick(c) for i,c in bids.items())
                or not tick(t+self.duration) or not tick(self.term+1)):
            raise ValueError("bids")
        owner=min(bids,key=lambda name:(bids[name],name))
        self.term+=1
        self.live=Lease(owner,self.term,t,t+self.duration)
        self.log.append(("grant",t,self.live))
        return self.live

    def report(self,t,key,kind):
        self.advance(t)
        if not self.live or key!=self.live or kind not in ("covered","released"):
            return False
        self.log.append((kind,t,key))
        if kind=="released":
            self.live=None
        return True


def chart(z,scale,offset=0.,target=.4):
    """Coordinates y = scale*z+offset. Report old value, new value,
    old derivative, new derivative, new metric, new Riemannian gradient."""
    if not all(isfinite(v) and abs(v)<=1000 for v in (z,scale,offset,target)) or abs(scale)<1e-6:
        raise ValueError("ill conditioned chart")
    y=scale*z+offset
    back=(y-offset)/scale
    derivative=(back-target)/scale
    metric=1/scale**2
    return (.5*(z-target)**2,.5*(back-target)**2,z-target,derivative,metric,derivative/metric)


def two_member(alpha,count):
    """Two equal continuous contributors, total clipped to [0,2]."""
    if not isfinite(alpha) or not 0<=alpha<=2 or not tick(count) or count>10000:
        raise ValueError("model")
    q=0.
    result=[q]
    for _ in range(count):
        q=min(2.,max(0.,q+2*alpha*(1-q)))
        result.append(q)
    return result


if __name__=="__main__":
    s=Slot()
    a=s.grant(0,{"B":2,"A":2})
    s.report(1,a,"covered")
    b=s.grant(3,{"B":3})
    print(s.log,s.report(3,a,"released"),s.live)
    print(chart(.8,2,.1))
    for alpha in (.25,.75,1.):
        print(alpha,two_member(alpha,5))
