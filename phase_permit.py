"""Chapter 46. In-memory example. A serialized authority and immutable revisions."""
from collections import defaultdict,deque
from dataclasses import dataclass,replace
from typing import Optional
import json

@dataclass(frozen=True)
class Candidate:
    key: str
    domain: tuple
    verified: int
    until: int                  # exclusive
    support: tuple
    parents: tuple=()
    role: bool=True
    ivhl: Optional[bool]=True      # None: role does not use this criterion
    late: int=8                 # tenths
    independent: bool=True
    feasible: bool=True
    authorized: bool=True
    value: int=15
    costs: tuple=(2,1,1,2,1)
    other_time: bool=True

def natural(x):
    return type(x) is int and x>=0

def basic(c):
    if (not c.key or len(c.domain)!=2 or not all(c.domain) or
        not natural(c.verified) or not natural(c.until) or c.until<=c.verified or
        not natural(c.late) or c.late>10 or type(c.value)!=int or
        len(c.costs)!=5 or not all(map(natural,c.costs)) or
        len(set(c.parents))!=len(c.parents) or len(set(c.support))!=len(c.support) or
        not all(c.support) or not all(c.parents) or
        any(type(x)!=bool for x in (c.role,c.independent,c.feasible,c.authorized,c.other_time))
        or c.ivhl is not None and type(c.ivhl)!=bool):
        raise ValueError("candidate")

def gates(c,now):
    basic(c)
    if not natural(now):
        raise ValueError("time")
    return {"role":c.role,
            "time":c.verified<=now<c.until and c.ivhl is not False and c.other_time and c.late>=8,
            "value":c.value-sum(c.costs)>=6,
            "evidence":bool(c.support) and c.independent,
            "resource":c.feasible, "boundary":c.authorized}

class Registry:
    def __init__(self):
        self.active={}
        self.children=defaultdict(set)
        self.blocked=set()
        self.epoch=0
        self.clock=0

    def _clock(self,now):
        if not natural(now) or now<self.clock:
            raise ValueError("clock")
        self.clock=now

    def check(self,key,domain,now):
        self._clock(now)
        queue=[key]
        seen=set()
        while queue:
            k=queue.pop()
            if k in seen:
                continue
            seen.add(k)
            c=self.active.get(k)
            if c is None or k in self.blocked:
                return False
            if c.domain!=domain or now>=c.until:
                return False
            queue.extend(c.parents)
        return True

    def commit(self,c,now,epoch):
        self._clock(now)
        if not natural(epoch) or epoch!=self.epoch or c.key in self.active:
            raise ValueError("stale snapshot or duplicate revision")
        fail=[k for k,v in gates(c,now).items() if not v]
        if not all(self.check(p,c.domain,now) for p in c.parents):
            fail.append("parent")
        if fail:
            return fail
        self.active[c.key]=c
        for p in c.parents:
            self.children[p].add(c.key)
        self.epoch+=1
        return []

    def invalidate(self,key,now):
        self._clock(now)
        if key not in self.active:
            raise KeyError(key)
        queue=deque([key])
        changed=set()
        while queue:
            k=queue.popleft()
            if k in self.blocked:
                continue
            self.blocked.add(k)
            changed.add(k)
            queue.extend(self.children[k])
        if changed:
            self.epoch+=1
        return sorted(changed)

def worth(c,n,d,required=False):
    if not all(map(natural,(c,n,d))) or type(required)!=bool:
        raise ValueError("scope")
    return required or n*d>c

BASE=Candidate("S1",("body-A","wet"),2,12,("site-1","site-2"))

def fixture():
    r=Registry()
    for k,ps in [("S1",()),("L1",("S1",)),("R1",("S1",)),("T1",("L1","R1")),("U1",())]:
        errors=r.commit(replace(BASE,key=k,parents=ps,support=("proof-"+k,) if k!="S1" else BASE.support),2,r.epoch)
        if errors:
            raise RuntimeError(errors)
    return r

def demo():
    r=fixture()
    decline=r.commit(replace(BASE,key="bad",late=7,value=12,authorized=False),3,r.epoch)
    before=r.check("T1",BASE.domain,4)
    mismatch=r.check("T1",("body-B","wet"),4)
    retired=r.invalidate("S1",5)
    return {"decline":decline,"before":before,"changed_body":mismatch,"blocked":retired,
            "can_run_after":r.check("T1",BASE.domain,5),
            "independent":r.check("U1",BASE.domain,5),
            "voluntary":[worth(7,j,2) for j in (3,4)]}

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))
