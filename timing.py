"""Exact checks for small deterministic examples in chapters 3 and 4. No devices or network."""
from fractions import Fraction as F
from graphlib import TopologicalSorter
from itertools import combinations
from math import log, isfinite
import json


def count(n, positive=False):
    if type(n) is not int or n < int(positive):
        raise ValueError("invalid quantity")
    return n


def cross_edges(edges, region, *, outbound=False):
    region = set(region)
    return [(a,b) for a,b in edges if (a in region) != (b in region)
            and (not outbound or a in region)]


def finish_times(graph):
    """Name -> (duration, release time, predecessors). Unlimited parallelism."""
    deps={name:tuple(pre) for name,(_,_,pre) in graph.items()}
    if any(not set(pre)<=graph.keys() for pre in deps.values()):
        raise ValueError("unknown predecessor")
    times={}
    for task in TopologicalSorter(deps).static_order():
        duration,release,_=graph[task]
        times[task]=count(duration)+max([count(release)]+[times[t] for t in deps[task]])
    return times


def inspection(perception=12):
    return finish_times({
        "observe":(4,0,()), "see":(perception,0,("observe",)),
        "map":(8,0,("observe",)), "ack1":(10,0,("see","map")),
        "ack2":(10,0,("ack1",)), "ack3":(10,0,("ack2",)),
        "act":(5,0,("ack3",)), "world":(20,0,("act",))
    })


def mincut(capacity, source, sink):
    """Enumerate terminal-separating directed cuts. Tiny networks only."""
    for v in capacity.values():
        count(v)
    nodes=set(x for pair in capacity for x in pair)
    if source==sink or not {source,sink}<=nodes or len(nodes)>16:
        raise ValueError("requires distinct terminals and at most sixteen nodes")
    others=sorted(nodes-{source,sink})
    def choices():
        for n in range(len(others)+1):
            for group in combinations(others,n):
                region=(source,)+group
                yield sum(capacity[e] for e in cross_edges(capacity,region,outbound=True)),region
    return min(choices())


def placement():
    demands={('A','B'):8, ('C','D'):8, ('B','D'):1}
    return {'A'+m:sum(demands[e] for e in cross_edges(demands,{'A',m})) for m in 'BCD'}


def route_budget(payload, capacity, deadline, fixed, compress=0):
    """Payload in bits, capacity in bits/ms. All non-transmission costs serialized."""
    duration=F(count(payload),count(capacity,True))
    frozen=count(fixed)+count(compress)
    available=count(deadline)-frozen
    return dict(finish_ms=float(duration+frozen),feasible=duration<=available,
                load=float(duration/available) if available>0 else None)


def retries(duration_ms, p, attempts=None):
    if isinstance(p,bool) or not isfinite(p) or not 0<=p<=1:
        raise ValueError('probability')
    duration_ms=count(duration_ms)
    p=F(p)
    if attempts is None:
        return (duration_ms/p if p else None, F(1 if p else 0))
    attempts=count(attempts)
    success=1-(1-p)**attempts
    return duration_ms*success/p if p else duration_ms*attempts,success


def risk(m):
    count(m,True)
    return F((m-1)**2,4)+F(4,m)


def best_window(maximum):
    """Return the minimizing window, breaking exact ties toward the shorter one."""
    return min(range(1,count(maximum,True)+1),key=risk)


def run():
    edges=['sc','cm','ms','cr','rp','pr','rc']
    cap={('s','u'):8,('s','v'):7,('u','h'):3,('v','h'):2,('h','t'):9}
    rate,inside=mincut(cap,'s','t')
    return {
        'boundary':[[''.join(e) for e in cross_edges(edges,scope)] for scope in ('scmr','scmrp')],
        'round_trip_ms':sum([4,12,37,17,5]),
        'pipeline_ms':[inspection(d)['world'] for d in (12,1)],
        'minimum_cut':{'capacity':rate,'source_side':list(inside)},
        'placements':placement(),
        'payload':[route_budget(p,5000,30,10,x) for p,x in [(120000,0),(80000,0),(80000,6)]],
        'consensus_s':[round(log(10)/lam,3) for lam in (1,3)],
        'speedup':round(1800/801,3),
        'expected_success_ms':[float(retries(100,F(2,5))[0]),float(retries(160,F(4,5))[0])],
        'risk':[str(risk(i)) for i in range(1,8)],
        'best_window':best_window(100),
    }


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
