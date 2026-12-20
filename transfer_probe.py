"""Chapter 169. Separate memoization, a surface shortcut and a relation on two ids."""
from itertools import permutations
from math import log, exp, expm1, isfinite
import json


def decay(value, drive, rate, dt):
    if not all(type(v) in (int,float) and isfinite(v) and v>=0 for v in (value,drive,rate,dt)):
        raise ValueError('finite non-negative inputs required')
    if rate==0:
        return value + dt*drive
    x=-rate*dt
    return value*exp(x)+drive*(-expm1(x))/rate


# The assessor stores an independently prepared matching sheet.
TRUTH={frozenset(p) for p in ((13,91),(32,4),(77,12),(81,30))}


def world(i,j):
    return frozenset((i,j)) in TRUTH


def benchmark():
    original={13:'A',91:'A',32:'B',4:'B'}
    renamed={77:'X',12:'X',81:'Y',30:'Y'}
    colors={77:'red',12:'blue',81:'red',30:'blue'}
    seen={(a,b):world(a,b) for a,b in permutations(original,2)}
    cases=[('repeat',original,original),('rename',renamed,renamed),('scramble',renamed,colors)]
    out={}
    for key,owner,visible in cases:
        rows=[(a,b,visible[a],visible[b]) for a,b in permutations(owner,2)]
        labels=[world(a,b) for a,b,u,v in rows]
        for kind,predictions in {
            'cache':[seen.get((a,b)) for a,b,u,v in rows],
            'surface':[u==v for a,b,u,v in rows],
            'relation':[owner[a]==owner[b] for a,b,u,v in rows]}.items():
            check=[(x,y) for x,y in zip(predictions,labels) if x is not None]
            out[key,kind]=dict(trials=len(rows),covered=len(check),correct=sum(x==y for x,y in check),
                               false_join=sum(x and not y for x,y in check),
                               missed=sum(y and not x for x,y in check))
    return {s+'_'+k:v for (s,k),v in out.items()}


def group_by_source(order, owner):
    buckets={}
    for event in order:
        buckets.setdefault(owner[event],[]).append(event)
    return frozenset(frozenset(b) for b in buckets.values())


if __name__=='__main__':
    print(json.dumps(dict(counts=benchmark(),impulse=decay(1,.1,log(2)/2,2)),indent=2))
