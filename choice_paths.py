"""Chapter 170. A finite causal model for the path through E, Theta and Psi."""
from fractions import Fraction as F
from itertools import product
import json

PROBS=((F(1,5),F(4,5)),(F(1,10),F(9,10)),(F(1,4),F(3,4)),(F(1,5),F(4,5)))


def path(start, pins=None, tables=PROBS):
    """Pins replace conditional mechanisms, not a selection of observed outcomes."""
    if pins is None:
        pins={}
    if start not in (0,1) or any(k not in range(4) or v not in (0,1) for k,v in pins.items()):
        raise ValueError('binary model')
    p=F(start)
    result=[]
    for k,(low,high) in enumerate(tables):
        if not 0<=low<=1 or not 0<=high<=1:
            raise ValueError('probabilities')
        p=F(pins[k]) if k in pins else low+(high-low)*p
        result.append(p)
    return result


def enumerate_paths(start,pins):
    mass=[F(0) for i in range(4)]
    for row in product((0,1),repeat=4):
        prev=start
        weight=F(1)
        for k,dest in enumerate(row):
            chance=F(pins[k]) if k in pins else PROBS[k][prev]
            weight*=chance if dest else (1-chance)
            prev=dest
        for i,x in enumerate(row):
            mass[i]+=weight*x
    return mass


def surface(success,workload):
    if not 0<=workload<=1 or len(success)!=2 or any(not 0<=p<=1 for p in success):
        raise ValueError('need two success rates and the second stratum share')
    a,b=success
    return a*(1-workload)+b*workload


def example():
    return dict(paths=[[str(p) for p in path(i)] for i in [0,1]],
                cuts=[[str(path(1,{j:b})[-1]-path(0,{j:b})[-1]) for b in (0,1)] for j in range(3)],
                rates=[str(surface((F(19,20),F(3,5)),x)) for x in (F(1,2),F(1,10))])


if __name__=='__main__':
    print(json.dumps(example(),indent=2))
