"""Chapter 94. Exact finite-horizon robust predecessors and a constructed factorial probe."""
import json

def viable(cap,compact,disturbance=(0,1)):
    if (type(cap)!=int or cap<0 or not disturbance or any(type(w)!=int or w<0 for w in disturbance)
            or any(type(flag)!=bool for flag in compact)):
        raise ValueError("invalid resource problem")
    values=[set() for _ in range(len(compact)+1)]
    policies=[{} for _ in compact]
    values[-1]=set(range(cap+1))
    for i in reversed(range(len(compact))):
        choices=(("full",2),("brief",1)) if compact[i] else (("full",2),)
        for x in range(cap+1):
            for a,c in choices:
                if all(x-c-w in values[i+1] for w in disturbance):
                    values[i].add(x)
                    policies[i][x]=a
                    break
    return dict(values=[sorted(v) for v in values],policy=policies)

def check_commitments(decisions):
    spec={"pending":"continue","forbidden":"deny","changed":"review"}
    return all(decisions.get(k)==v for k,v in spec.items())

def evaluate(m,c,overlap=0):
    """Two independent charges plus one shared-coordination cost, all in synthetic value units."""
    if type(m)!=bool or type(c)!=bool or type(overlap)!=int or overlap<0:
        raise ValueError("invalid conditions")
    valid=[True]*6+[False]*2
    answers=[int(ok) for ok in valid]
    reads=[m and (not c or ok) for ok in valid]
    predictions=[int(r) for r in reads]
    hits=sum(x==y for x,y in zip(predictions,answers))
    cost=4*m+2*sum(reads)+c*(2+len(valid))+int(m and c)*overlap
    return dict(reads=sum(reads),hits=hits,cost=cost,value=10*hits-cost)

def factorial(overlap=0):
    scores={f"{m}{c}":evaluate(bool(m),bool(c),overlap) for m in (0,1) for c in (0,1)}
    v=lambda key:scores[key]["value"]
    return dict(scores=scores,interaction=v("11")-v("10")-v("01")+v("00"))

def demo():
    return dict(ordinary=viable(6,[True]*3),withdrawn=viable(6,[True,False,True]),
                light=factorial(),heavy=factorial(30),
                review=[check_commitments(dict(pending="continue",forbidden="deny",changed=k))
                        for k in ("continue","review")])
if __name__=="__main__":
    print(json.dumps(demo(),indent=2))

