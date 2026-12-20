"""Chapter 60. Weighted graph metrics and finite-state belief update."""
from math import fsum,isfinite,isclose,log

STATES=("ground","flow","turbulent","critical","gas")
TRANSITIONS=(
 (.65,.18,.02,.1,.05),
 (.10,.65,.10,.1,.05),
 (.10,.15,.45,.2,.10),
 (.10,.35,.25,.2,.10),
 (.10,.10,.15,.3,.35),
)


def distribution(p):
    p=tuple(p)
    if not p or not all(0<=x<=1 for x in p) or not isclose(fsum(p),1,abs_tol=1e-12,rel_tol=0):
        raise ValueError("probability vector")
    return p


def measures(activations, edges, capacity, goals):
    a=tuple(activations)
    if not isfinite(capacity) or capacity<=0 or not all(0<=x<=1 for x in a):
        raise ValueError("activations")
    p=distribution(goals)
    focus=1. if len(p)==1 else 1+fsum(x*log(x) for x in p if x)/log(len(p))
    num=den=bad=0.
    for i,j,s in edges:
        if (type(i) is not int or type(j) is not int or i==j or
            not 0<=i<len(a) or not 0<=j<len(a) or not -1<=s<=1):
            raise ValueError("edge")
        weight=a[i]*a[j]
        num+=weight*s
        bad+=weight*(s<0)
        den+=weight
    return (fsum(a)/capacity,num/den if den else None,bad/den if den else None,focus)


def update(old, transitions, likelihood):
    p=distribution(old)
    n=len(p)
    matrix=tuple(distribution(row) for row in transitions)
    if len(matrix)!=n or any(len(row)!=n for row in matrix):
        raise ValueError("transition dimensions")
    pred=tuple(fsum(w*row[j] for w,row in zip(p,matrix)) for j in range(n))
    if likelihood is None:
        return pred,"missing"
    l=tuple(likelihood)
    if len(l)!=n or not all(isfinite(x) and x>=0 for x in l):
        raise ValueError("likelihood")
    m=max(l)
    scaled=tuple(a*(b/m) for a,b in zip(pred,l)) if m else (0.,)*n
    total=fsum(scaled)
    if total==0:
        return pred,"unsupported"
    return tuple(x/total for x in scaled),"updated"


if __name__=="__main__":
    for signs in ((1,1,1,-1),(1,-1,-1,-1)):
        e=[(i,(i+1)%4,s) for i,s in enumerate(signs)]
        print(measures([.75]*4,e,4,[.9,.1]))
    p=(.2,)*5
    for l in (None,(.05,.7,.05,.15,.05),(.05,.1,.55,.2,.1)):
        q,status=update(p,TRANSITIONS,l)
        print(status,[round(x,6) for x in q])
