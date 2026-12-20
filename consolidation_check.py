"""Chapter 45. Discrete reliability gates and a grouped, held-out merge audit."""
from dataclasses import dataclass
from math import expm1, isfinite, log, log2
from statistics import mean
import json

def exponential_minimum(p0, alpha, beta, window):
    """None signals impossible, 'zero_decay' means no finite half-life suffices."""
    if not (0<=p0<=1 and 0<alpha<=1 and 0<beta<1 and isfinite(window) and window>=0):
        raise ValueError("limits")
    if p0<alpha:
        return None
    if not window:
        return 0.0
    if p0==alpha:
        return "zero_decay"
    return max(window/(-log2(beta)),window/log2(p0/alpha))

def sampled_gate(points, alpha, beta, slope=None):
    """For a known Lipschitz bound, also return a sufficient interval certificate."""
    points=tuple(points)
    if not points or points[0][0]!=0 or not 0<alpha<=1 or not 0<beta<1:
        raise ValueError("domain")
    if slope is not None and (not isfinite(slope) or slope<0):
        raise ValueError("slope")
    threshold=max(alpha,beta*points[0][1])
    last=None
    passes,certified=True,slope is not None
    for t,p in points:
        if not isfinite(t) or not 0<=p<=1:
            raise ValueError("sample")
        passes=passes and p>=threshold
        if last is not None:
            dt=t-last[0]
            if dt<=0: raise ValueError("time")
            if slope is not None:
                if abs(p-last[1])>slope*dt+1e-12:
                    raise ValueError("slope contradicted")
                certified=certified and min(p,last[1])-slope*dt/2>=threshold
        last=t,p
    return {"sample_pass":passes,"certified":passes and certified}

def hold_step(y,x,dt,tau):
    if not all(map(isfinite,(y,x,dt,tau))) or dt<0 or tau<=0:
        raise ValueError("filter")
    gain=-expm1(-dt/tau)
    return (1-gain)*y+gain*x

@dataclass(frozen=True)
class Frame:
    group: str
    surface: str
    slip: int

def episodes(frames):
    rows={}
    for f in frames:
        if (not f.group or not f.surface or type(f.slip)!=int or f.slip not in (0,1)
                or rows.setdefault(f.group,f)!=f):
            raise ValueError("invalid or mixed evidence group")
    return rows

def audit(training, holdout, tolerance=0.0, min_groups=2, saving=1):
    if (not 0<=tolerance<=1 or type(min_groups)!=int or min_groups<1
            or not isfinite(saving)):
        raise ValueError("design")
    tr,te=episodes(training),episodes(holdout)
    if tr.keys() & te.keys() or not tr or not te:
        raise ValueError("empty or leakage")
    def by_surface(rows):
        d={}
        for f in rows.values():
            d.setdefault(f.surface,[]).append(f.slip)
        return d
    train,test=by_surface(tr),by_surface(te)
    if train.keys()!=test.keys() or any(len(x)<min_groups for d in (train,test) for x in d.values()):
        raise ValueError("missing or underrepresented stratum")
    combined=mean(f.slip for f in tr.values())
    report={}
    for key,ys in sorted(test.items()):
        local=mean(train[key])
        base=mean((y-local)**2 for y in ys)
        pooled=mean((y-combined)**2 for y in ys)
        report[key]={"groups":len(ys),"local":local,"loss_split":base,
                    "loss_merged":pooled,"delta":pooled-base}
    return {"merged":combined,"strata":report,
            "accept":saving>0 and all(v["delta"]<=tolerance for v in report.values())}

def sample(prefix="train", repeats=1, same=False):
    return [Frame(prefix+s+str(i),s,y)
            for s,bits in [("dry","0001"),("wet","0001" if same else "1110")]
            for i,y in enumerate(map(int,bits)) for _ in range(repeats)]

def demo():
    return {"minimum":exponential_minimum(.8,.6,.5,6),
            "dip":sampled_gate([(0,.8),(2,.75),(3,.5),(4,.76),(6,.71)],.6,.5),
            "mismatch":audit(sample(repeats=10),sample("new"),.05),
            "matched":audit(sample(same=True),sample("new",same=True)),
            "pulse":[hold_step(0,1,.1,1),hold_step(hold_step(0,1,.1,1),0,1.9,1)]}

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))
