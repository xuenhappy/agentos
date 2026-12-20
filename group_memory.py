"""Chapter 137. Explicitly shared, minimal event summaries and causal linear filters."""
from dataclasses import dataclass
from math import isfinite,expm1,fsum


@dataclass(frozen=True)
class Report:
    task:str
    claim:int
    source:str
    kind:str
    time:int
    share:bool=True


def episodes(reports,roster):
    """Example domain: at most one role per kind per handoff.
    Event time is a shared clock. Conflicting receipts need review.
    """
    groups={}
    for r in reports:
        if r.share is not True or r.source not in roster:
            continue
        if (not r.task or type(r.claim) is not int or r.claim<=0 or
                r.kind not in ("gap","join","verified") or type(r.time) is not int or r.time<0):
            raise ValueError("event")
        d=groups.setdefault((r.task,r.claim),{})
        d.setdefault(r.kind,set()).add((r.source,r.time))
    out={}
    for key,d in groups.items():
        if any(len(v)!=1 for v in d.values()):
            out[key]=("conflict",None)
        elif len(d)<3:
            out[key]=("unknown",None)
        else:
            a,b,c=[next(iter(d[k])) for k in ("gap","join","verified")]
            if not a[1]<=b[1]<=c[1] or b[0]==c[0]:
                out[key]=("review",None)
            else:
                out[key]=("complete",c[1]-a[1])
    return out


def cascade(inputs,taus=(1.,5.,25.),step=1.):
    """At each stage assume its sampled input held for this update."""
    if len(taus)!=3 or not all(isfinite(v) and v>0 for v in (*taus,step)):
        raise ValueError("time scales")
    gain=[-expm1(-step/t) for t in taus]
    state=[0.]*3
    for v in inputs:
        if not 0<=v<=1:
            raise ValueError("signal")
        for i,k in enumerate(gain):
            state[i]+=k*(v-state[i])
            v=state[i]
        yield tuple(state)


def traffic(sizes,rate,summary_rate):
    if (not sizes or not all(type(n) is int and n>0 for n in sizes)
            or not all(isfinite(n) and n>=0 for n in (rate,summary_rate))):
        raise ValueError("traffic")
    n=sum(sizes)
    g=len(sizes)
    flat=rate*n*(n-1)
    local=rate*sum(k*(k-1) for k in sizes)
    return flat,local,g*(g-1)*summary_rate


if __name__=="__main__":
    demo=(Report("gate",8,"A","gap",1),Report("gate",8,"B","join",3),
          Report("gate",8,"C","verified",5))
    print(episodes((*demo,demo[0]),set("ABC")))
    for i,q in enumerate(cascade([1.]*3+[0.]*27),1):
        if i in (1,3,5,10,20,30):
            print(i,*(round(x,4) for x in q))
    print(traffic([5]*4,2,1))
