"""Chapter 168. Offline evidence and local permission review, never a real grant."""
from dataclasses import dataclass, asdict
from math import isfinite
import json


@dataclass(frozen=True)
class Event:
    key: str
    context: str
    tick: int
    closed: bool
    independent: bool


def evidence(items, context, now, half):
    if (not isinstance(context,str) or not context or type(now)!=int or now < 0 or
            type(half) not in (int,float) or not isfinite(half) or half<=0):
        raise ValueError('invalid evaluation frame')
    total = passed = assisted = 0.
    seen={}
    for row in items:
        if (not isinstance(row,Event) or type(row.tick)!=int or not 0<=row.tick<=now or
                type(row.key)!=str or not row.key or type(row.context)!=str or not row.context or
                type(row.independent)!=bool or type(row.closed)!=bool):
            raise ValueError('invalid event')
        if row.key in seen:
            if seen[row.key]!=row:
                raise ValueError('conflicting event')
            continue
        seen[row.key]=row
        if row.context!=context:
            continue
        weight=2**(-(now-row.tick)/half)
        if not row.independent:
            assisted+=weight
            continue
        total+=weight
        if row.closed:
            passed+=weight
    return dict(weight=total, closed=passed, assisted=assisted,
                rate=passed/total if total else None)


def odds_update(prior, yes, no):
    if any(type(x) not in (int,float) or not 0<=x<=1 for x in (prior,yes,no)):
        raise ValueError('invalid probability')
    top=prior*yes
    marginal=top+(1-prior)*no
    if not marginal:
        raise ValueError('conditioning on a null event')
    return top/marginal


@dataclass(frozen=True)
class Certificate:
    domain: str
    until: int
    requires: tuple


def screen(records,versions,now):
    if type(now)!=int or now<0:
        raise ValueError('invalid audit time')
    out={}
    for row in records:
        if (not isinstance(row,Certificate) or type(row.domain)!=str or not row.domain or
            row.domain in out or type(row.until)!=int or row.until<0 or
            type(row.requires)!=tuple or not row.requires):
            raise ValueError('invalid certificate')
        if any(type(k)!=str or not k or type(v)!=str or not v for k,v in row.requires):
            raise ValueError('invalid dependency')
        if len(dict(row.requires))!=len(row.requires):
            raise ValueError('ambiguous dependency')
        stale=[k for k,v in row.requires if versions.get(k)!=v]
        out[row.domain]=dict(expired=now>=row.until, mismatched=stale)
    return out


def example():
    data=[Event(str(i),'lab',0,True,True) for i in range(8)]
    data+=[Event('current','lab',20,False,True),Event('coach','lab',20,True,False)]
    papers=[Certificate('list',30,(('format','2'),)),
            Certificate('move',30,(('body','a'),('clock','u'))),
            Certificate('handoff',30,(('clock','u'),('format','2')))]
    return dict(lab=evidence(data,'lab',20,10),home=evidence(data,'home',20,10),
                after_failure=odds_update(.8,.1,.5),
                screen=screen(papers,{'format':'2','clock':'u','body':'b'},20),
                papers=[asdict(p) for p in papers])


if __name__=='__main__':
    print(json.dumps(example(),indent=2))
