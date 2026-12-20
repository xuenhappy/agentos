"""Chapter 43. Scalar accessibility and independent discrete retention options."""
from dataclasses import dataclass
from math import isfinite, expm1, log
import json

def access(initial, decay, boost, elapsed):
    if not all(isfinite(x) and x>=0 for x in (initial, decay, boost, elapsed)) or initial>1:
        raise ValueError("access and rates")
    rate=decay+boost
    if not isfinite(rate):
        raise ValueError("overflow")
    if rate==0:
        return initial
    mass=-expm1(-rate*elapsed)
    return (1-mass)*initial + mass*(boost/rate)

@dataclass(frozen=True)
class Mode:
    name:str
    cost:int
    value:int
    fidelity:int

def choose(records, budget):
    """(event id, mandatory fidelity in tenths, menu), one option per event."""
    if type(budget)!=int or budget<0:
        raise ValueError("budget")
    seen=set()
    layers=[{0:(0,None,None)}]
    for event, floor, modes in records:
        if not event or event in seen or type(floor)!=int or not 0<=floor<=10:
            raise ValueError("event or floor")
        seen.add(event)
        labels=set()
        next_layer={}
        for a in modes:
            if (not a.name or a.name in labels or type(a.cost)!=int or a.cost<0
                 or type(a.value)!=int or type(a.fidelity)!=int or not 0<=a.fidelity<=10):
                raise ValueError("mode")
            labels.add(a.name)
            if a.fidelity<floor:
                continue
            for before,(value,_,_) in layers[-1].items():
                after=before+a.cost
                score=value+a.value
                if after<=budget and (after not in next_layer or next_layer[after][0]<score):
                    next_layer[after]=(score,before,(event,a.name))
        layers.append(next_layer)
    if not layers[-1]:
        return None
    last=min(layers[-1], key=lambda x:(-layers[-1][x][0],x))
    result={"cost":last,"value":layers[-1][last][0],"choices":[]}
    for layer in reversed(layers[1:]):
        _,last,action=layer[last]
        result["choices"].append(action)
    result["choices"].reverse()
    return result

SKIP=Mode("skip",0,0,0)
RECORDS=(
 ("incident",9,(SKIP,Mode("brief",1,7,6),Mode("full",3,8,10))),
 ("routine",0,(SKIP,Mode("brief",1,5,7),Mode("full",3,6,10))),
 ("repair",0,(SKIP,Mode("index",1,2,4),Mode("full",2,6,10))))

def demo():
    return {"access":[access(1,log(2),0,2),access(.25,log(2),log(2),1)],
            "by_budget":[choose(RECORDS,i) for i in range(9)]}

if __name__=="__main__":
    print(json.dumps(demo(),indent=2))
