"""Chapter 44. Certified age bins and a small exact structure portfolio."""
from dataclasses import dataclass
from itertools import combinations
import json

def count(v):
    return type(v) is int and v>=0

def coverage(bins, width, floor):
    """A row is (start inclusive, end exclusive, relevance, certified grade or None).
    Times and weights are integers. Input covers the full age window without overlaps.
    """
    if not count(width) or width==0 or not count(floor) or floor>10:
        raise ValueError("domain")
    cursor=raw=weighted=unknown=unknown_weight=mass=0
    accepted=[]
    for start,end,weight,grade in bins:
        if not all(map(count,(start,end,weight))) or start!=cursor or start>=end:
            raise ValueError("partition")
        span=end-start
        mass+=weight*span
        if grade is None:
            unknown+=span
            unknown_weight+=weight*span
        elif not count(grade) or grade>10:
            raise ValueError("grade")
        elif grade>=floor:
            raw+=span
            weighted+=weight*span
            if accepted and accepted[-1][1]==start:
                accepted[-1][1]=end
            else:
                accepted.append([start,end])
        cursor=end
    if cursor!=width or mass==0:
        raise ValueError("incomplete or weight zero")
    return {"days":[raw,raw+unknown], "weighted":[weighted,weighted+unknown_weight],
            "mass":mass,"runs":accepted,
            "prefix":accepted[0][1] if accepted and accepted[0][0]==0 else 0}

@dataclass(frozen=True)
class Structure:
    key:str
    covers:frozenset
    cost:tuple

def least_cost(models, required, caps):
    """Only independent costs, disjunctive coverage, and preapproved models."""
    models=tuple(models)
    required=set(required)
    if len(caps)!=5 or not all(map(count,caps)):
        raise ValueError("five caps")
    keys=set()
    for s in models:
        if not s.key or s.key in keys or len(s.cost)!=5 or not all(map(count,s.cost)):
            raise ValueError("invalid structure")
        keys.add(s.key)
    best=None
    for k in range(len(models)+1):
        for group in combinations(models,k):
            costs=tuple(sum(s.cost[i] for s in group) for i in range(5))
            if any(x>b for x,b in zip(costs,caps)):
                continue
            if not required.issubset(set().union(*(s.covers for s in group))):
                continue
            item=(sum(costs),costs,tuple(sorted(s.key for s in group)))
            if best is None or item<best:
                best=item
    return best

BINS=((0,2,1,9),(2,5,1,4),(5,6,1,None),(6,8,2,8),(8,11,1,3),(11,12,3,10))
RULES=(Structure("L",frozenset("ab"),(2,1,2,1,1)),
       Structure("R",frozenset("cd"),(2,1,2,1,1)),
       Structure("G",frozenset("abcd"),(3,1,1,5,2)),
       Structure("H",frozenset("abc"),(1,1,1,1,1)))

def demo():
    return {"floors":{str(g):coverage(BINS,12,g) for g in [8,9]},
            "relaxed":least_cost(RULES[:3],"abcd",(5,5,5,5,5)),
            "strict":least_cost(RULES[:3],"abcd",(5,5,5,3,5)),
            "extended":least_cost(RULES,"abcd",(5,5,5,3,5))}

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))
