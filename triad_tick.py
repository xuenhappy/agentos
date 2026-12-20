"""Chapter 93. Simultaneous proposals, event priority and six small cross-views."""
from dataclasses import dataclass,asdict
import json

@dataclass(frozen=True)
class X:
    tick:int=0
    h:int=0
    e:tuple=()
    theta:int=0
    gain:int=2
    paused:bool=False
    quota:int=3

def eligible(s):
    return (all(type(v)==int for v in (s.tick,s.h,s.theta,s.gain,s.quota)) and
            s.tick>=0 and abs(s.h)<=12 and abs(s.theta)<=2 and s.gain in (1,2)
            and type(s.paused)==bool and 0<=s.quota<=3 and type(s.e)==tuple
            and len(s.e)<=3 and all(type(v)==int and abs(v)<=12 for v in s.e))

def views(s):
    return dict(CW=s.gain,WC=abs(s.h),MW=s.theta,WM=s.h,
                CM=not s.paused,MC=max(map(abs,s.e),default=0))

def step(s,inp,events=(),order="WMC"):
    if (not eligible(s) or type(inp)!=int or abs(inp)>4 or sorted(order)!=list("CMW")
            or any(e not in ("pause","resume","emit") for e in events)):
        raise ValueError("bad boundary")
    pause="pause" in events or (s.paused and "resume" not in events)
    # Effective pause blocks the whole step. Each active role costs one unit.
    v=views(s)
    log=dict(sample=inp,views=v,charge=0,output=None)
    if pause or s.quota<3:
        log["reason"]="paused" if pause else "budget"
        return X(s.tick+1,s.h,s.e,s.theta,s.gain,pause,s.quota),log
    plans={}
    for role in order:
        if role=="W":
            d=inp+v["MW"]-s.h
            plans[role]=s.h+max(-v["CW"],min(v["CW"],d))
        if role=="M":
            e=(s.e+(v["WM"],))[-3:] if v["CM"] else s.e
            plans[role]=(e,s.theta)
        if role=="C":
            plans[role]=1 if max(v["WC"],v["MC"])>=3 else 2
    h=plans["W"]
    after=X(s.tick+1,h,*plans["M"],plans["C"],False,s.quota)
    if not eligible(after): raise ValueError("invalid proposal")
    log.update(charge=3,reason="advanced")
    if "emit" in events: log["output"]=h
    return after,log

def demo():
    ret=[]
    for theta in (0,1):
        s=X(theta=theta)
        run=[]
        for inp,events in ((4,()),(4,("emit",)),(0,()),(0,("pause","emit")),
                           (-2,("resume",)),(-2,("emit",)),(0,()),(0,("emit",))):
            s,log=step(s,inp,events)
            run.append(dict(events=events,state=asdict(s),**log))
        ret.append(run)
    return ret

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))

