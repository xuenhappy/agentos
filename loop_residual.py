"""Chapter 91. Synthetic feedback router. All levels issue evidence, never permissions."""
from dataclasses import dataclass,asdict,replace
import json

@dataclass(frozen=True)
class Feedback:
    action:str
    episode:int
    predicted:int
    observed:int
    risk:int=0
    new:int=0
    relevant:int=0
    emergency:bool=False

@dataclass(frozen=True)
class State:
    history:tuple=()
    streak:int=0
    last_episode:int=-1
    review:bool=False
    identity:int=0
    permission:int=0

def score(f,streak):
    return min(4,abs(f.observed-f.predicted))+2*f.risk+f.new+min(2,streak)+f.relevant

def route(state,f):
    if (not isinstance(f.action,str) or not f.action or type(f.episode)!=int or f.episode<0 or
        any(type(x)!=int or x not in (0,1) for x in (f.risk,f.new,f.relevant)) or
        any(type(x)!=int for x in (f.predicted,f.observed)) or type(f.emergency)!=bool):
        raise ValueError("invalid feedback")
    for old in state.history:
        if old.action==f.action:
            if old!=f: raise ValueError("conflicting evidence")
            return state,dict(kind="duplicate")
    if f.episode<=state.last_episode:
        raise ValueError("out of order, replay stream first")
    delta=f.observed-f.predicted
    streak=(state.streak if state.last_episode+1==f.episode else 0)+1 if abs(delta)>=2 else 0
    priority=score(f,streak)
    report=dict(kind="event",residual=delta,priority=priority,
                direct=["TCE","h"] if f.emergency else [],
                promote=f.emergency or priority>=6,
                review_started=not state.review and streak>=3,
                review_ended=state.review and streak==0)
    return replace(state,history=state.history+(f,),streak=streak,
                   last_episode=f.episode,review=streak>=3 or (state.review and streak>0)),report

def demo():
    state=State()
    out=[]
    for i,x in enumerate((9,7,7,7,10)):
        f=Feedback(f"gate-{i}",i,10,x,relevant=1)
        state,report=route(state,f)
        out.append(dict(episode=i,**report,streak=state.streak,review=state.review))
    return out

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))

