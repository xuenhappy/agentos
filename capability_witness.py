"""Chapter 133. Finite observation tests and illustrative feedback dynamics."""
from itertools import combinations
from math import isfinite
from capability_route import experiment


def witness(rows):
    """keys are discrete observed views, values the evaluated capability."""
    seen={}
    for position,(view,value) in enumerate(rows):
        if view in seen:
            start,old=seen[view]
            if value!=old:
                return start,position
        else:
            seen[view]=(position,value)
    return None


def probes(matrix):
    """Return one smallest discriminating set for a finite noiseless library."""
    if not matrix or not matrix[0] or len(matrix)>12 or len(matrix[0])>18:
        raise ValueError("empty or oversized matrix")
    width=len(matrix[0])
    if any(len(row)!=width for row in matrix):
        raise ValueError("inconsistent dimensions")
    for k in range(width+1):
        for columns in combinations(range(width),k):
            if len({tuple(row[i] for i in columns) for row in matrix})==len(matrix):
                return columns
    return None


def library():
    return tuple(tuple(experiment(mode,*case) for case in
                       ((False,0),(True,0),(False,2)))
                 for mode in ("cached","conditional","search"))


def feedback(gain,steps=8,level=.02):
    if (not isfinite(gain) or gain<0 or type(steps) is not int or
            not 0<=steps<=10000 or not 0<=level<=1):
        raise ValueError("unstable inputs")
    rows=[level]
    for _ in range(steps):
        rows.append(min(1.,.04+gain*rows[-1]))
    return rows


if __name__=="__main__":
    matrix=library()
    print(probes(matrix))
    print(witness([(("door","open"),0),(("door","open"),1)]))
    for g in (.6,1.2):
        print(g,[round(x,6) for x in feedback(g)])
