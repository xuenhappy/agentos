"""Chapter 61. Fixed-rate retrospective recovery evaluation, no external packages."""
from dataclasses import dataclass
from math import isfinite, fsum


@dataclass(frozen=True)
class Sample:
    quality: tuple
    floor: tuple
    reference: tuple
    rate: float
    speed: float
    eligible: bool
    available: int


def evaluate(samples, hold, step=1., due=None):
    """Samples are in event order. available is the tick a verdict becomes known.

    All samples must have resolved at evaluation. A failed or absent sample
    cannot be silently filled. Rates are held over [tick, tick+1).
    """
    if (type(hold) is not int or hold < 1 or not isfinite(step) or step <= 0 or
            (due is not None and (not isfinite(due) or due < 0))):
        raise ValueError("hold, step or deadline")
    start=confirm=known=None
    clock=cost=before_cost=before_clock=0.
    streak=count=0
    all_good=True
    for i,s in enumerate(samples):
        if i==0:
            loss=[0.]*len(s.quality)
        if (not loss or not len(loss)==len(s.quality)==len(s.floor)==len(s.reference)
                or not all(0<=x<=1 for v in (s.quality,s.floor,s.reference) for x in v)
                or not all(isfinite(x) and x>=0 for x in (s.rate,s.speed))
                or type(s.available) is not int or s.available<i or type(s.eligible) is not bool):
            raise ValueError("invalid sample or missing feedback")
        count+=1
        good=s.eligible and all(q>=f for q,f in zip(s.quality,s.floor))
        all_good=all_good and good
        if not good:
            streak=0
        else:
            if streak==0:
                first_cost,first_clock=cost,clock
                last=s.available
            last=max(last,s.available)
            streak+=1
            if streak==hold and start is None:
                start,confirm,known=i+1-hold,i,last
                before_cost,before_clock=first_cost,first_clock
        cost+=step*s.rate
        clock+=step*s.speed
        for j,(r,q) in enumerate(zip(s.reference,s.quality)):
            loss[j]+=step*max(0,r-q)
    if not count:
        raise ValueError("empty history")
    restored=None if start is None else start*step
    return dict(start=restored,confirm=None if confirm is None else confirm*step,
                evidence=None if known is None else known*step,censored=start is None,
                by_due=None if start is None or due is None else restored<=due,
                robust=all_good,loss=tuple(loss),total_cost=cost,
                cost_to_start=before_cost if start is not None else None,
                internal_steps=before_clock if start is not None else None)


def preservation(weights, valid, retained):
    """All keys refer to original functional identities, not representation ids."""
    if (not retained<=valid<=weights.keys()
        or not all(isfinite(w) and w>0 for w in weights.values())):
        raise ValueError("invalid identity or weight")
    return (fsum(weights[k] for k in retained)/fsum(weights[k] for k in valid)
            if valid else None)


def example():
    q=(.15,.30,.91,.65,.90,.92,.95)
    return [Sample((v,),(.9,),(1.,),cost,speed,True,8 if i==4 else i)
            for i,(v,cost,speed) in enumerate(zip(q,(4,3,5,2,2,2,2),(2,1,3,2,1,1,1)))]


if __name__=="__main__":
    rows=example()
    for window in (rows,rows[:6]):
        print(evaluate(window,3,due=5))
    print(preservation(dict(goal=4,source=3,context=1,old=2),
                       {"goal","source","context"},{"goal","source"}))
