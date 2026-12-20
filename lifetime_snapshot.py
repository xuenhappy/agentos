"""Chapter 92. Immutable learning snapshots, a synthetic one-dimensional adjustment."""
from dataclasses import asdict,dataclass,replace
import json

@dataclass(frozen=True)
class Action:
    key:str
    context:str
    baseline:int
    version:int
    applied:int

@dataclass(frozen=True)
class Evidence:
    action:Action
    observed:int

@dataclass(frozen=True)
class State:
    version:int=0
    correction:int=0
    epoch:int=0
    allowed:bool=True
    pending:tuple=()
    receipts:tuple=()
    subject:str="D1"

@dataclass(frozen=True)
class Proposal:
    base:State
    correction:int

def issue(s,key,context,baseline):
    if not s.allowed: raise ValueError("permission")
    if (not isinstance(key,str) or not key or not isinstance(context,str) or not context
        or type(baseline)!=int or any(a.key==key for a in s.pending)
        or any(e.action.key==key for e in s.receipts)):
        raise ValueError("invalid or duplicate")
    return replace(s,pending=s.pending+(Action(key,context,baseline,s.version,s.correction),))

def accept(s,key,observed):
    if type(observed)!=int: raise ValueError("measurement")
    for old in s.receipts:
        if old.action.key==key:
            if old.observed!=observed: raise ValueError("conflict")
            return s
    action=next((a for a in s.pending if a.key==key),None)
    if not action: raise ValueError("not issued")
    return replace(s,pending=tuple(a for a in s.pending if a!=action),
                   receipts=s.receipts+(Evidence(action,observed),))

def revoke(s):
    return replace(s,allowed=False,epoch=s.epoch+1)

def fit(s):
    # Predict raw observations as baseline + correction. Observations are independent of forecasts.
    if not s.allowed: raise ValueError("permission")
    if len(set(e.action.context for e in s.receipts))<2: raise ValueError("coverage")
    cost=lambda c:sum(abs(e.action.baseline+c-e.observed) for e in s.receipts)
    c=min(range(-4,5),key=lambda x:(cost(x),abs(x-s.correction),x))
    return Proposal(s,c)

def commit(s,p,held_out):
    if not s.allowed or s!=p.base: raise ValueError("stale")
    if fit(s)!=p: raise ValueError("untrusted proposal")
    keys={e.action.context for e in s.receipts}
    if not held_out: raise ValueError("empty")
    for context,base,obs in held_out:
        if (not isinstance(context,str) or not context or context in keys
             or type(base)!=int or type(obs)!=int):
            raise ValueError("held-out overlap or input")
        keys.add(context)
    loss=lambda c:sum(abs(base+c-y) for _,base,y in held_out)
    if loss(p.correction)>=loss(s.correction): raise ValueError("no gain")
    return replace(s,version=s.version+1,correction=p.correction)

def demo():
    s=issue(issue(issue(State(),"j1","A",10),"j2","B",10),"j3","A",10)
    s=accept(accept(s,"j2",7),"j1",7)
    p=fit(s)
    h=(("C",10,7),)
    s1=commit(s,p,h)
    s2=accept(s1,"j3",8)
    return dict(before=asdict(s),after=asdict(s2),holdout=h,
                predicted_before=10+s.correction,predicted_after=10+s2.correction)
if __name__=="__main__":
    print(json.dumps(demo(),indent=2))

