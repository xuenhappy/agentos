"""Counterfactual protocols over a small, fully disclosed workload."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Trial:
    trace: tuple
    sources: tuple
    correct: int
    cost: int


def learn(inside, outside, permit=True):
    # The external process is a scripted test double, not a human participant.
    current = 5
    seen = {}
    states, sources = [], []
    cost = 0
    for k, load in enumerate((4, 5, 6, 7, 6, 8, 5, 9, 6, 7), 1):
        decision = int(load >= current)
        actual = int(load >= 7)
        seen[load] = actual
        states.append((load,current,decision,actual))
        cost += 1
        if k == 4:
            candidates = []
            if outside:
                cost += 6
                candidates.append(("external",7))
            if inside:
                cost += 2
                fits = [t for t in range(4,10) if all(int(x>=t)==y for x,y in seen.items())]
                if len(fits)==1:
                    candidates.append(("internal",fits[0]))
            if permit and candidates and len({v for _,v in candidates}) == 1:
                current = candidates[0][1]
                sources.extend(s for s,v in candidates)
    return Trial(tuple(states), tuple(sources), sum(a==b for _,_,a,b in states), cost)


def repeated(strategy, versioned=True):
    """Charge execution, verification, retrieval, building and remediation."""
    if strategy not in ("explicit","episode","skill"):
        raise ValueError("strategy")
    cost = misses = reopened = 0
    entries = {}
    for revision, xs in ((1,(1,2,1,3,4,2)),(2,(1,2,5,1,5,2))):
        for x in xs:
            key = revision if versioned else 0
            if strategy == "episode":
                key = key,x
            cost += 1  # independent verification
            if strategy == "explicit":
                guess = revision*x
                cost += 8
            else:
                cost += 1  # lookup
                if key not in entries:
                    misses += 1
                    entries[key] = revision if strategy=="skill" else revision*x
                    cost += 14 if strategy=="skill" else 8
                if strategy == "skill":
                    cost += 1
                    guess = x*entries[key]
                else:
                    guess = entries[key]
            if guess != revision*x:
                reopened += 1
                cost += 8
                # Handle this failed call explicitly without repairing the bad key.
    return cost, misses, reopened


if __name__ == "__main__":
    for inside in (False, True):
        for outside in (False, True):
            trial = learn(inside,outside)
            print(trial.sources,trial.correct,trial.cost,10*trial.correct-trial.cost)
    for policy in ("explicit","episode","skill"):
        print(policy,repeated(policy))
    print("unversioned",repeated("skill",False))
