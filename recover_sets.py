"""Chapters 158–159. Reference calculations on finite, completely observed models."""
from __future__ import annotations
import json
from fractions import Fraction as F
from math import ceil
from collections.abc import Mapping, Iterable

def robust_layers(table: Mapping[int,Mapping[str,Iterable[int]]],
                  allowed: Iterable[int], target: Iterable[int]):
    """Minimum guaranteed hitting times and a policy that witnesses each finite time.
    Bad states are left out of allowed. No transition may be silently discarded.
    Target is a first-hit goal. Its continued invariance must be checked separately.
    """
    allowed, target = frozenset(allowed), frozenset(target)
    if not target <= allowed or not allowed <= set(table):
        raise ValueError("unknown allowed state or forbidden target")
    frozen = {}
    for x in sorted(allowed):
        frozen[x] = {a:frozenset(dest) for a,dest in table[x].items()}
        if any(not d for d in frozen[x].values()):
            raise ValueError("empty disturbance set")
        if any(z not in table for d in frozen[x].values() for z in d):
            raise ValueError("missing successor definition")
    rank = dict.fromkeys(sorted(target), 0)
    policy = {}
    while True:
        added = {}
        for x,actions in frozen.items():
            if x in rank:
                continue
            for u,after in actions.items():
                if all(y in rank for y in after):
                    added[x] = u
                    break
        if not added:
            break
        layer = 1 + max(rank.values(),default=-1)
        rank.update(dict.fromkeys(added,layer))
        policy.update(added)
    return rank, policy

def queue_table(cap=8, arr=3, service=5):
    if any(type(v) is not int or v<0 for v in (cap,arr,service)):
        raise ValueError("counts must be nonnegative integers")
    return {q:({"drain":{min(cap+1, max(0,q+a-service)) for a in range(arr+1)}}
               if q<=cap else {}) for q in range(cap+2)}

def keeping(table, target):
    """States with a control that keeps every immediate successor in target."""
    group = frozenset(target)
    return {q for q in group if any(dest and set(dest)<=group for dest in table[q].values())}

def withheld(alarms:int,seen:int,available:int,threshold:F):
    """Smallest number of genuine unseen normal reports needed. None if impossible."""
    if (not isinstance(threshold,F) or not 0<threshold<=1 or
        any(type(v) is not int or v<0 for v in (alarms,seen,available))
        or not 0<seen or alarms>seen):
        raise ValueError("invalid evidence or threshold")
    n = max(0,ceil(alarms / threshold - seen))
    return n if n<=available else None

def relay(samples,lo=5,hi=8):
    if not 0<=lo<hi: raise ValueError("require separated thresholds")
    mode=False
    for sample in samples:
        if type(sample) is not int or sample<0: raise ValueError("invalid occupancy")
        if sample>=hi: mode=True
        elif sample<=lo: mode=False
        yield int(mode)

def lag(g:F, delay:int, rounds=12):
    if delay not in (0,1) or type(rounds) is not int or rounds<0:
        raise ValueError("invalid lag or number of rounds")
    x=y=F(1)
    out=[x]
    for _ in range(rounds):
        x,y=y,y-g*(x if delay else y)
        out.append(y)
    return out

def demo():
    t=queue_table()
    goal={0,1,2}
    rank,witness=robust_layers(t,range(9),goal)
    return dict(rank=rank,witness=witness,maintained=keeping(t,goal)==goal,
                saturated=robust_layers(queue_table(service=3),range(9),goal)[0],
                relay=list(relay([7,8,7,8,7,8,6,5,6])),minimum=withheld(2,4,6,F(7,20)),
                delay=[list(map(float,lag(F(6,5),d))) for d in [0,1]])
if __name__=='__main__':
    print(json.dumps(demo(),ensure_ascii=False,indent=2))
