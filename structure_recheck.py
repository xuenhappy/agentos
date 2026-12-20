"""Chapter 81. Version-bound review closure and finite payback examples."""
from math import exp, fsum, isfinite, log, log1p
from collections import defaultdict, deque

def review_scope(dependencies, changed, budget):
    """Return impacted, ready for first review, and the blocked remainder.

    dependencies[target] is the set of all required parents. Roots are declared
    explicitly. changed contains nodes with newly supplied, validated values.
    No downstream dependency is cleared by this discovery pass.
    """
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid capacity")
    deps = {k:set(v) for k,v in dependencies.items()}
    reverse = defaultdict(set)
    for k, parents in deps.items():
        if not parents <= deps.keys():
            raise ValueError("unknown dependency")
        for p in parents:
            reverse[p].add(k)
    changed=set(changed)
    if not changed <= deps.keys():
        raise ValueError("undeclared origin")
    if any(deps[k] for k in changed):
        raise ValueError("only root replacements in this example")
    affected=set()
    queue=deque(changed)
    while queue:
        for k in reverse[queue.popleft()]:
            if k not in affected:
                affected.add(k)
                queue.append(k)
    ready=sorted(k for k in affected if not deps[k] & affected)[:budget]
    return sorted(affected),ready,sorted(affected-set(ready))

def stability(old, positive, negative, dt):
    """Exact constant-rate local step on [0,1]."""
    if not all(map(isfinite,(old,positive,negative,dt))) or not 0<=old<=1 or min(positive,negative,dt)<0:
        raise ValueError("invalid state or rates")
    rate=fsum((positive,negative))
    if not rate:
        return old
    base=positive/rate
    return min(1.,max(0.,base+(old-base)*exp(-rate*dt)))

def payback(ceiling, fixed, half_life):
    """First time gross expected savings meet fixed outlay. None if no finite time."""
    if not all(map(isfinite,(ceiling,fixed,half_life))) or min(ceiling,fixed,half_life)<=0:
        raise ValueError("positive finite inputs required")
    if ceiling<=fixed:
        return None
    q=fixed/ceiling
    if q<.5:
        return -half_life*log1p(-q)/log(2.)
    return half_life*(log(ceiling)-log(ceiling-fixed))/log(2.)
