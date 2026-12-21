"""Chapter 76. Deterministic service accounting, not a trained FWLT.

At tick zero a verified site binding exists. Assume persistent records survive every
reset. On the common probe tick, the route switches and needs one verification
slot. Each expired reset cache requires two warm-up slots. This model
tests scheduling only, with time measured in service slots.
"""
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import product
import json

MODES = ("continuous", "wake", "reset")


@dataclass(frozen=True)
class Run:
    mode: str
    quiet: int
    budget: int
    deadline: int
    quiet_cost: int
    repair: int
    spent: int
    delay: int | None
    status: str


def run(mode: str, quiet: int, budget: int, deadline: int, period: int = 4) -> Run:
    if mode not in MODES or any(type(k) is not int or k < 0
                                for k in (quiet, budget, deadline, period)) or period < 3:
        raise ValueError('non-negative integer parameters and a period >= 3 required')
    remaining = budget
    missing = 0
    for k in range(1, quiet + 1):
        charge = 1              # monitor
        next_missing = missing
        if mode == 'continuous':
            charge += 1         # refresh at every quiet tick
        elif mode == 'reset':
            if k % period == 0:
                charge += 2     # commit and discard transient bindings
                next_missing = 2
            elif missing:
                charge += 1     # rebuild one binding from persistent state
                next_missing -= 1
        if remaining < charge:
            spent = budget - remaining
            return Run(mode, quiet, budget, deadline, spent, missing, spent, None, 'idle_limit')
        remaining -= charge
        missing = next_missing
    if mode == 'wake':
        missing = 2
    idle = budget - remaining
    needed = missing + 1        # the last slot validates and returns a new decision
    used = min(needed, remaining)
    delay = needed if used == needed else None
    status = 'limit' if delay is None else 'late' if delay > deadline else 'ok'
    return Run(mode, quiet, budget, deadline, idle, missing, idle + used, delay, status)


def demo():
    rows = [run(mode, base + phase, budget, deadline)
            for mode, base, phase, budget, deadline in
            product(MODES, (4, 12), range(4), (24, 40), (1, 3))]
    counts = {}
    for mode, budget, deadline in product(MODES, (24, 40), (1, 3)):
        key = f'{mode}-{budget}-{deadline}'
        counts[key] = dict(Counter(r.status for r in rows
                                   if (r.mode, r.budget, r.deadline) == (mode, budget, deadline)))
    return {"grid": counts, "runs": [asdict(r) for r in rows]}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
