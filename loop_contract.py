"""Chapter 95. Full finite transition comparison for two work registers."""
from itertools import product
import json

def clip(x):
    return min(2,max(-2,x))

def step(state,delta,requested,allowed,current,kind="dense"):
    if (len(state)!=2 or any(type(x)!=int or abs(x)>2 for x in state)
            or type(delta)!=int or abs(delta)>1 or
            any(type(x)!=bool for x in (requested,allowed,current))):
        raise ValueError("invalid input")
    a,b=state
    if kind=="dense":
        nxt=(clip(a+delta),a)
    elif kind=="sparse":
        # Dirty destinations use the same frozen sources.
        scratch={}
        if delta: scratch[0]=clip(a+delta)
        if b!=a: scratch[1]=a
        nxt=(scratch.get(0,a),scratch.get(1,b))
    elif kind=="inplace":
        a=clip(a+delta)
        nxt=(a,a)
    else:
        raise ValueError("unknown variant")
    emit=bool(requested and allowed and current and nxt[1]>=1)
    return nxt,emit

def compare(kind):
    report=dict(checked=0,state_mismatch=0,emit_mismatch=0,witness=None)
    for a,b in product(range(-2,3),repeat=2):
        for args in product((-1,0,1),*[ (False,True) ]*3):
            ref=step((a,b),*args)
            alt=step((a,b),*args,kind=kind)
            report["checked"]+=1
            report["state_mismatch"]+=int(ref[0]!=alt[0])
            report["emit_mismatch"]+=int(ref[1]!=alt[1])
            if ref[1]!=alt[1] and report["witness"] is None:
                report["witness"]=dict(state=(a,b),inputs=args,expected=ref,actual=alt)
    return report

def trace(kind):
    s=(0,0)
    out=[]
    for delta in (1,0,-1,0):
        s,emit=step(s,delta,True,True,True,kind)
        out.append(dict(state=s,emit=emit))
    return out

def demo():
    return dict(sparse=compare("sparse"),inplace=compare("inplace"),
                traces={k:trace(k) for k in ("dense","sparse","inplace")})

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))

