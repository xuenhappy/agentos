"""Chapter 8. Auditable measurement on aligned functional nodes and snapshots."""
import json
from math import fsum, isfinite, log, exp

def nonnegative(v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not isfinite(v) or v<0:
        raise ValueError("expected a finite nonnegative number")
    return v

def unit(v):
    if nonnegative(v)>1:raise ValueError("expected [0,1]")
    return v

def distribution(weights):
    n=len(weights)
    if not n:raise ValueError("no function roster")
    total=fsum(nonnegative(v) for v in weights)
    if not total:return {'status':'no_evidence','C':None,'N':n}
    p=[v/total for v in weights]
    entropy=-fsum(x*log(x) for x in p if x)
    return dict(status='single' if n==1 else 'ok',N=n,entropy=entropy,
                effective=exp(entropy),squares=fsum(v*v for v in p),
                C=None if n==1 else min(1.,max(0.,1-entropy/log(n))))

def concentration(activity,impact,alpha):
    unit(alpha)
    if activity.keys()!=impact.keys():raise ValueError("mismatched function roster")
    a=distribution(activity.values())
    q=distribution(impact.values())
    c=None
    if alpha==1:c=a['C']
    elif alpha==0:c=q['C']
    elif a['C'] is not None and q['C'] is not None:c=alpha*a['C']+(1-alpha)*q['C']
    return dict(activity=a,impact=q,alpha=alpha,C=c)

def delta(a,b):
    u=a|b
    return len(a^b)/len(u) if u else 0.

def difference(old,new,beta):
    """Nodes and loops are stable, aligned IDs. Edges map a directed pair to a weight."""
    if len(beta)!=4 or abs(fsum(unit(b) for b in beta)-1)>1e-12:
        raise ValueError("four weights with sum 1 required")
    for nodes,edges,loops in (old,new):
        for (a,b),w in edges.items():
            if a not in nodes or b not in nodes:raise ValueError("edge outside roster")
            unit(w)
    v,e,l=old
    vv,ee,ll=new
    both=e.keys() & ee.keys()
    dw=fsum(abs(e[k]-ee[k]) for k in both)/len(both) if both else 0.
    terms=(delta(v,vv),delta(set(e),set(ee)),delta(l,ll),dw)
    return dict(terms=list(terms),D=fsum(b*t for b,t in zip(beta,terms)),common=len(both))

def ratio(pair):
    n,d=pair
    if type(d)!=int or type(n)!=int or n<0 or n>d:raise ValueError("invalid counts")
    return n/d if d else None

def plasticity(distance,weeks,reference,treated,control,retained,gain,mandatory=True):
    if not nonnegative(weeks) or not nonnegative(reference):raise ValueError("invalid scale")
    if type(mandatory)!=bool:raise ValueError("missing mandatory check")
    r=unit(distance)/weeks
    a,b,p=ratio(treated),ratio(control),ratio(retained)
    e=None if a is None or b is None else max(0,a-b)
    f=None if p is None or gain is None else p*unit(gain)
    if not mandatory:f=0.
    ok=e is not None and f is not None
    return dict(rate=r,experience=e,retention_gain=f,mandatory=mandatory,
                per_week=r*e*f if ok else None,normalized=min(1,r/reference)*e*f if ok else None)

def approvals(scores):
    """Evidence windows with all proposed changes approved, as in Fig. 8.12."""
    active=False
    run=0
    for i,x in enumerate(scores,1):
        if x is None:
            run=0
            continue
        x=unit(x)
        meets=x<=.3 if active else x>=.8
        run=run+1 if meets else 0
        if run==(2 if active else 3):
            active=not active
            yield i,active
            run=0

def demo():
    ids='ABCD'
    a={k:250 for k in ids}
    q=dict(zip(ids,[17,1,1,1]))
    old=(set(ids),{tuple(k):1 for k in ['AB','BC','CD','DA']},set())
    new=(set(ids),{tuple(k):1 for k in ['AB','BC','CD','AC']},set())
    change=difference(old,new,[0,1,0,0])
    return dict(ranking=[distribution(w) for w in [[5,5,0,0],[7,1,1,1]]],
                measures=[concentration(a,q,b) for b in [.25,.75]], change=change,
                plasticity=plasticity(change['D'],2,.25,(12,16),(4,16),(9,10),.8),
                edits=list(approvals([.82,.85,.81,.55,.29,.49,.28,.26])))
if __name__=='__main__':print(json.dumps(demo(),indent=2))
