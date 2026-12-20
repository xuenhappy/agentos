"""Chapter 138. Facts about completed intervals cannot confer future authority."""
from dataclasses import dataclass
from math import hypot,log,exp,fsum,isfinite
from collections import Counter,defaultdict


@dataclass(frozen=True,order=True)
class Fact:
    event:str
    member:str
    start:int
    end:int


def audit(logs,horizon):
    """One post, verified historical service, common clock, complete observations.
    Returns conflicting event ids or uncovered, overlapping, extra, and total ticks.
    """
    if type(horizon) is not int or horizon<=0:
        raise ValueError("horizon")
    versions=defaultdict(set)
    for log in logs:
        for f in log:
            if (type(f.event) is not str or type(f.member) is not str or not f.event or not f.member or type(f.start) is not int or type(f.end) is not int
                    or not 0<=f.start<f.end<=horizon):
                raise ValueError("invalid fact")
            versions[f.event].add(f)
    conflict=tuple(sorted(k for k,v in versions.items() if len(v)>1))
    if conflict:
        return conflict,None
    delta=defaultdict(Counter)
    for group in versions.values():
        f=next(iter(group))
        delta[f.start][f.member]+=1
        delta[f.end][f.member]-=1
    active=Counter()
    last=gap=overlap=extra=total=0
    for t in sorted(set(delta)|{horizon}):
        n=len(active)
        dt=t-last
        gap+=dt*(n==0)
        overlap+=dt*(n>1)
        extra+=dt*max(0,n-1)
        total+=dt*n
        for name,count in delta[t].items():
            active[name]+=count
            if not active[name]:
                del active[name]
        last=t
    return (), (gap,overlap,extra,total)


def measures(velocity,edges,roles):
    nodes=set(velocity)
    if not nodes or nodes!=set(roles):
        raise ValueError("roster")
    adj={n:set() for n in nodes}
    for i,j in edges:
        if i==j or i not in nodes or j not in nodes:
            raise ValueError("edge")
        adj[i].add(j)
        adj[j].add(i)
    n=len(nodes)
    sizes=[]
    while nodes:
        stack=[nodes.pop()]
        count=0
        while stack:
            count+=1
            for b in adj[stack.pop()]:
                if b in nodes:
                    nodes.remove(b)
                    stack.append(b)
        sizes.append(count)
    unit=[]
    for x,y in velocity.values():
        s=hypot(x,y)
        if not isfinite(s):
            raise ValueError("velocity")
        if s:
            unit.append((x/s,y/s))
    align=None if not unit else hypot(fsum(x for x,y in unit),fsum(y for x,y in unit))/len(unit)
    entropy=-sum((m/n)*log(m/n) for m in Counter(roles.values()).values())
    return align,1-max(sizes)/n,entropy


def trace(events,decay,t):
    """Distinct verified event weights with onset time."""
    if not isfinite(decay) or decay<0 or not isfinite(t) or t<0:
        raise ValueError("time")
    if not all(0<=s<=t and isfinite(w) for s,w in events.values()):
        raise ValueError("event")
    return fsum(w*exp(-decay*(t-s)) for s,w in events.values())


SCHEDULES=(
    [Fact("a","A",0,3),Fact("b","B",6,10)],
    [Fact("a","A",0,7),Fact("b","B",3,10)],
    [Fact("a","A",0,5),Fact("b","B",4,8),Fact("c","C",9,10)])
if __name__=="__main__":
    for samples in SCHEDULES:
        print(audit([samples,samples],10))
    print(measures(dict(zip("ABCD",[(1,0)]*2+[(-1,0)]*2)),["AB","CD"],dict(zip("ABCD","xxyy"))))
    print(trace({"a":(0,1),"b":(4,1)},log(2)/4,8))
