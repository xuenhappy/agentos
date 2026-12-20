"""Chapter 96. Candidate placement with hard filters and integer cost accounting."""
from dataclasses import dataclass
import json

@dataclass(frozen=True)
class Option:
    name:str
    latency_ms:int
    error_ms:int
    quality:int
    slots:int
    permitted:bool
    ttl:int
    costs:tuple   # one-time description, formation, maintenance; per-use activation/execution/coordination/verification
    current:bool=False

def options():
    return (Option("global",5000,0,100,6,True,30,(0,0,0,1,90,2,4)),
            Option("online",1150,40,96,5,True,30,(0,0,0,8,36,6,8),True),
            Option("body",320,45,95,3,True,30,(35,165,0,2,6,3,7)),
            Option("map",1450,15,99,1,True,2,(0,0,1,1,1,2,1)),
            Option("archive",400,70,89,2,False,0,(1,0,1,2,3,1,1)))

def choose(rows,n,deadline=1200,age=1,slots=6,qmin=95,dmax=50):
    if (any(type(x)!=int or x<0 for x in (n,deadline,age,slots,qmin,dmax)) or not n or qmin>100):
        raise ValueError("protocol")
    costs={}
    rejected={}
    rank=[]
    names=set()
    for r in rows:
        if (not isinstance(r.name,str) or not r.name or r.name in names or
            type(r.permitted)!=bool or type(r.current)!=bool or len(r.costs)!=7 or
            any(type(x)!=int or x<0 for x in (r.latency_ms,r.error_ms,r.quality,r.slots,r.ttl,*r.costs))
            or r.quality>100):
            raise ValueError("invalid candidate")
        names.add(r.name)
        checks={"permission":r.permitted,"latest":r.latency_ms<=deadline,
                "quality":r.quality>=qmin,"error":r.error_ms<=dmax,
                "slots":r.slots<=slots,"fresh":r.ttl>=age}
        bad=[k for k,v in checks.items() if not v]
        if bad:
            rejected[r.name]=bad
            continue
        cost=sum(r.costs[:3])+n*sum(r.costs[3:])
        costs[r.name]=cost
        rank.append((cost,not r.current,r.latency_ms,r.name))
    return dict(n=n,costs=costs,rejected=rejected,winner=min(rank)[-1] if rank else None)

def demo():
    return dict(base=[choose(options(),n) for n in (1,5,6,10)],
                short=choose(options(),1,deadline=600),
                missed=choose(options(),6,deadline=300))

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))

