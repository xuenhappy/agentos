"""Ch. 160. Fixed bins and finite-sample bounds. Integer percent forecasts.
One record per opportunity. No causal claim for unobserved outcomes.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from collections import defaultdict
from typing import Optional
import json

@dataclass(frozen=True)
class Record:
    event: str
    body: str
    percent: Optional[int]
    observed: Optional[int]
    limited: bool = False

def audit(records, *, baseline=False, by_body=False, monotone=False):
    """Report factual calibration or bound calibration for no-intervention forecasts.
    monotone=True assumes that limiting cannot cause overload (Y1 <= Y0).
    A missing outcome contributes [0,1] to bounds, never to a point estimate.
    """
    seen=set()
    bins=defaultdict(lambda:[0,0,0,0,0,0,0])
    missing=0
    for r in records:
        if not r.event or not r.body or r.event in seen:
            raise ValueError("need a unique id and body")
        seen.add(r.event)
        if type(r.limited) is not bool or (r.observed is not None and
            (type(r.observed) is not int or r.observed not in (0,1))):
            raise ValueError("bad label")
        if r.percent is None:
            missing+=1
            continue
        if type(r.percent) is not int or not 0<=r.percent<=100:
            raise ValueError("integer percent required")
        key=(r.body if by_body else "合并",min(9,r.percent//10))
        row=bins[key]
        row[0]+=1
        row[1]+=r.percent
        y=r.observed
        if y is None or (baseline and r.limited):
            row[3]+=1
            if baseline and monotone and y==1 and r.limited:
                row[2]+=1
            continue
        row[2]+=y
        row[3]+=y
        row[4]+=1
        row[5]+=r.percent-100*y
        row[6]+=(r.percent-100*y)**2
    count=len(seen)-missing
    known=sum(row[4] for row in bins.values())
    cells=[]
    for (body,k),(n,p,l,h,m,d,s) in sorted(bins.items()):
        cells.append(dict(group=body,bin_left=10*k,count=n,p=F(p,100*n),
              observed_count=m,rate_bounds=(F(l,n),F(h,n)),known_gap=F(d,100*m) if m else None))
    return dict(total=len(seen),forecast_missing=missing,label_unavailable=count-known,
                known_ece=F(sum(abs(row[5]) for row in bins.values()),100*known) if known else None,
                known_brier=F(sum(row[6] for row in bins.values()),10000*known) if known else None,
                cells=cells)

def experiment():
    def sample(group,events,positives,limited=False):
        return [Record(group+str(k),group,80,int(k<positives),limited) for k in range(events)]
    a=sample('无干预',60,30)+sample('限流',40,10,True)
    b=sample('旧',50,30)+sample('新',50,50)
    return {'实际策略':audit(a),'原配额':audit(a,baseline=True),
            '原配额且假设单调':audit(a,baseline=True,monotone=True),
            '分机身':audit(b,by_body=True),'合并':audit(b)}

if __name__=='__main__':
    print(json.dumps(experiment(),ensure_ascii=False,default=str,indent=2))
