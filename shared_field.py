"""Chapter 134. Task-weighted spatial coverage and joint potential on a line."""
from dataclasses import dataclass
from math import isfinite,fsum


@dataclass(frozen=True)
class Source:
    name: str
    x: float
    capacity: tuple
    age: float=0.
    confidence: float=1.


def local(x,sources,radius=2.,ttl=4.,visible=None):
    """Compact linear kernel, explicit support. Unknown mean when support is zero."""
    if not all(isfinite(v) for v in (x,radius,ttl)) or radius<=0 or ttl<=0:
        raise ValueError("kernel")
    seen=set()
    mass=0.
    total=None
    for source in sources:
        if not source.name or source.name in seen:
            raise ValueError("need exactly one sample per source")
        seen.add(source.name)
        z=source.capacity
        if (not z or not all(isfinite(a) and a>=0 for a in z) or
                not isfinite(source.x) or not isfinite(source.age) or
                source.age<0 or not 0<=source.confidence<=1):
            raise ValueError("source")
        if total is None:
            total=[0.]*len(z)
        if len(total)!=len(z):
            raise ValueError("dimensions")
        if visible is not None and source.name not in visible:
            continue
        w=(max(0.,1-abs(source.x-x)/radius)*max(0.,1-source.age/ttl)
           *source.confidence)
        mass+=w
        for j,v in enumerate(z):
            total[j]+=w*v
    if not mass:
        return 0.,None,None
    if not all(isfinite(v) for v in total):
        raise ValueError("aggregate")
    return mass,tuple(total),tuple(a/mass for a in total)


def deficit(target,supply):
    if supply is None:
        return None
    if (not target or len(target)!=len(supply) or
            not all(isfinite(a) and a>=0 for a in (*target,*supply))):
        raise ValueError("quantities")
    return tuple(max(0.,a-b) for a,b in zip(target,supply))


def potential(x,z):
    if not all(isfinite(v) for v in (x,z)):
        raise ValueError("coordinates")
    error=z-(.2+.1*x)
    value=.5*(x-3)**2+2*error**2
    gx=3-x+.4*error
    gz=-4*error
    return value,gx,gz


DEMO=(Source("A",0,(1,0)),Source("B",1,(0,1),2),Source("C",3,(1,0)))
if __name__=="__main__":
    for x in range(5):
        m,s,v=local(x,DEMO)
        print(x,m,s,v,deficit((1,.6),s))
    print(potential(2,.1),potential(2.22,.4))


def transport(mass, right, left):
    """One-dimensional conservative update with reflecting endpoints."""
    if (not mass or len(right)!=len(mass)-1 or len(left)!=len(right)
            or not all(isfinite(x) and x>=0 for x in (*mass,*left,*right))):
        raise ValueError("invalid flux")
    ans=[]
    for k,v in enumerate(mass):
        outgoing=(right[k] if k<len(right) else 0)+(left[k-1] if k else 0)
        incoming=(right[k-1] if k else 0)+(left[k] if k<len(left) else 0)
        if outgoing>v or not isfinite(v-outgoing+incoming):
            raise ValueError("unavailable material")
        ans.append(v-outgoing+incoming)
    return tuple(ans)
