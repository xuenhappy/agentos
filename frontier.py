"""Replay the bounded examples in chapters 1 and 2. Python 3.10+, no external dependencies."""
from dataclasses import dataclass
from fractions import Fraction as F
import json
from kernel import recovery

TASKS = ('sign', 'period', 'route', 'terrain')
BUDGET = (6, 4)

@dataclass(frozen=True)
class Policy:
    task: str
    name: str
    compute: int
    clock: int
    quality: int

def natural(x):
    if type(x) is not int or x < 0:
        raise ValueError('expected a nonnegative integer')
    return x

def frontier(rows, budget=BUDGET, threshold=80, tasks=TASKS):
    """Per-task best. Unknown tasks and ambiguous duplicate keys are errors."""
    compute, clock = map(natural, budget)
    if natural(threshold) > 100:
        raise ValueError('threshold')
    chosen = dict.fromkeys(tasks)
    seen = set()
    for candidate in rows:
        t, key = candidate.task, (candidate.task, candidate.name)
        if t not in chosen or not isinstance(candidate.name,str) or not candidate.name or key in seen:
            raise ValueError('bad policy key')
        seen.add(key)
        if natural(candidate.quality) > 100:
            raise ValueError('quality')
        c = natural(candidate.compute)
        l = natural(candidate.clock)
        if c > compute or l > clock:
            continue
        best = chosen[t]
        if best is None or (-candidate.quality,candidate.name) < (-best.quality,best.name):
            chosen[t] = candidate
    return dict(
        quality=[p.quality if p is not None else None for p in chosen.values()],
        witness=[p.name if p is not None else None for p in chosen.values()],
        solved=[t for t,p in chosen.items() if p is not None and p.quality >= threshold],
    )

def candidates():
    baseline = [Policy(t, 'basic', 4, 3, q) for t,q in zip(TASKS,(90,81,72,60))]
    baseline += [Policy('route','slow',8,4,92),Policy('period','late',4,5,99)]
    improved = baseline + [Policy('route','compact',6,4,84)]
    shifted = [Policy(t,'revised',6,4,q) for t,q in zip(TASKS,(95,79,91,88))]
    return baseline, improved, shifted

def expectation(values, weights):
    if len(values) != len(weights) or sum(weights)!=1 or any(p<0 for p in weights):
        raise ValueError('invalid probability vector')
    return sum(x*p for x,p in zip(values, weights))

def effects(old, new, old_p, new_p):
    before = expectation(old,old_p)
    after = expectation(new,new_p)
    counterfactual = expectation(new,old_p)
    return (after-before, counterfactual-before, after-counterfactual)

def traces():
    def slow(repeated):
        z = F(0)
        for n in range(10):
            z = F(9,10)*z + F(int(repeated or n==0),10)
        return z
    return slow(False),slow(True)

def run():
    a,b,c = candidates()
    e = (90,45,18,32,16,13,11)
    before,after = (60,70,65,85),(72,74,61,93)
    changes = [v-u for u,v in zip(before,after)]
    uniform = [F(1,4)]*4
    shifted = [F(w,10) for w in (1,1,7,1)]
    return {
        'fixed': [frontier(table) for table in (a,b,c)],
        'extra_compute': [frontier(table,(8,4)) for table in (a,b)],
        'averages': [sum(frontier(table)['quality'])/4 for table in (a,b,c)],
        'adaptation': [float(expectation(changes,weights)) for weights in (uniform,shifted)],
        'first_in_band':next(i for i,x in enumerate(e) if x<=20),
        'stable_then_confirmed':list(recovery([-x for x in e],-20,3)),
        'change_with_components':list(map(float,effects((0,2),(0,3),[F(1,2)]*2,[F(9,10),F(1,10)]))),
        'isolated_and_sustained':list(map(float,traces())),
        'taskwise_vs_one_model':[sum(max(p) for p in zip((100,0),(0,100)))/2,
                                 max(sum(p)/2 for p in [(100,0),(0,100)])],
    }

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
