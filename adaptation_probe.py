"""Chapter 47. Small synthetic routing probe. No hardware control."""
from dataclasses import dataclass
from itertools import product
import json

@dataclass(frozen=True)
class Trial:
    key:str
    channels:tuple
    mode:int
    shifted:int
    answer:int

def panel(tag,shift=None,invert=False):
    rows=[]
    for x,m,s,d in product(range(2),repeat=4):
        if shift is not None and s!=shift: continue
        rows.append(Trial(f"{tag}-{x}{m}{s}{d}",(d,x),m,s,x^m^s^int(invert)))
    return rows

def validate(rows):
    seen=set()
    for r in rows:
        if (not r.key or r.key in seen or len(r.channels)!=2 or any(type(x)!=int or x not in (0,1)
             for x in (*r.channels,r.mode,r.shifted,r.answer))):
            raise ValueError("duplicate or bad input")
        seen.add(r.key)
    if not seen:
        raise ValueError("empty panel")
    return seen

def fit(level,train,calibration):
    """Learn a sensor, a context bit and a compensation bit in separate stages."""
    if type(level)!=int or not 0<=level<=3:
        raise ValueError("level")
    if validate(train)&validate(calibration) or any(x.shifted for x in train):
        raise ValueError("split")
    channel=0
    offset=route=0
    cost=0
    if level>=1:
        channel=min(range(2),key=lambda k:sum((r.channels[k]^r.mode)!=r.answer for r in train))
        cost+=2*len(train)
    if level>=2:
        offset=min(range(2),key=lambda b:sum((r.channels[channel]^(r.mode*b))!=r.answer for r in train))
        cost+=2*len(train)
    if level>=3:
        route=min(range(2),key=lambda b:sum((r.channels[channel]^(r.mode*offset)^(b*r.shifted))!=r.answer
                                         for r in calibration))
        cost+=2*len(calibration)
    return (channel,offset,route),cost

def predict(policy,channel_values,mode,shifted):
    k,b,r=policy
    return channel_values[k]^(b*mode)^(r*shifted)

def compare(train,calibration,evaluation):
    """Test labels never enter fit. Identical allowance of 48+3*n primitive operations."""
    if (validate(train)|validate(calibration)) & validate(evaluation):
        raise ValueError("evaluation leakage")
    result=[]
    for level in range(4):
        policy,training=fit(level,train,calibration)
        if training>48: raise ValueError("training budget")
        hits=[predict(policy,r.channels,r.mode,r.shifted)==r.answer for r in evaluation]
        result.append(dict(agent=level,policy=policy,learn=training,online=len(hits)*(1+policy[1]+policy[2]),
                           correct=sum(hits),n=len(hits)))
    return result

def recovery(scores,limit=8,hold=2):
    if type(hold)!=int or hold<1 or not scores or type(limit)!=int or not 0<=limit<=10:
        raise ValueError("protocol")
    if any(type(x)!=int or not 0<=x<=10 for x in scores):
        raise ValueError("score")
    run=0
    for i,x in enumerate(scores):
        run=run+1 if x>=limit else 0
        if run>=hold: return {"entry":i+1-hold,"confirmed":i}
    return None

def demo():
    t,c=panel("train",0),panel("cal",1)
    return dict(transfer=compare(t,c,panel("test",1)),
                stable=compare(t,c,panel("test",0)),
                wrong=compare(t,c,panel("test",1,True)),
                recovery=[recovery(s) for s in ([3,8,7,8,9],[3,8,9,8,9],[3,8,7,8,7])])

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))
