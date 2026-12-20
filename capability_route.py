"""Chapter 132. Observable route choices under matched interventions."""
from dataclasses import dataclass
from heapq import heappop, heappush
from math import isfinite


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    seconds: int
    exposure: int


EDGES=(Edge("S","A",2,0),Edge("A","G",2,2),
       Edge("S","B",3,0),Edge("B","G",3,0),
       Edge("A","B",2,0))


def plan(start,goal,blocked=(),weight=0,edges=EDGES):
    """For a fixed nonnegative exposure price. No extra pathwise constraints."""
    if not isfinite(weight) or weight<0:
        raise ValueError("weight")
    adj={}
    closed=set(blocked)
    for e in edges:
        if not all(isfinite(x) and x>=0 for x in (e.seconds,e.exposure)):
            raise ValueError("edge costs")
        if (e.source,e.target) not in closed:
            adj.setdefault(e.source,[]).append(e)
    dist={start:0}
    parent={}
    work=[(0,start)]
    while work:
        cost,v=heappop(work)
        if dist[v]!=cost:
            continue
        if v==goal:
            path=[goal]
            while path[-1]!=start:
                path.append(parent[path[-1]])
            return tuple(reversed(path)),cost
        for e in adj.get(v,()):
            c=cost+e.seconds+weight*e.exposure
            if not isfinite(c):
                raise ValueError("path cost")
            if c<dist.get(e.target,float("inf")):
                parent[e.target]=v
                dist[e.target]=c
                heappush(work,(c,e.target))
    return None


def experiment(mode,closed=False,weight=0):
    if mode not in ("cached","conditional","search"):
        raise ValueError("policy")
    blocked={("A","G")} if closed else set()
    if mode=="cached":
        route=("S","A","G")
    elif mode=="conditional":
        route=("S","B","G") if closed else ("S","A","G")
    else:
        answer=plan("S","G",blocked,weight)
        if answer is None:
            return None,"no_route"
        route=answer[0]
    if any(edge in blocked for edge in zip(route,route[1:])):
        return route,"withheld"
    return route,"admissible"


if __name__=="__main__":
    for scenario in ((False,0),(True,0),(False,2)):
        print(scenario,[experiment(p,*scenario) for p in ("cached","conditional","search")])
    print("after first move",plan("A","G",{("A","G")}))
