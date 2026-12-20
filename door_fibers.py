"""Chapter 18. Exact fiber check for a finite deterministic total table.

Inputs and projected states are hashable. Rejection is an observation,
not a missing entry. No contact with physical devices.
"""
from dataclasses import dataclass
from json import dumps


@dataclass(frozen=True)
class Result:
    status: str
    checked: int
    witness: tuple = ()
    coarse: tuple = ()


def check(states, actions, projection, transitions, budget=None):
    """For each projected state and action compare observed result and successor."""
    states, actions = tuple(states), tuple(actions)
    if len(set(states)) != len(states) or len(set(actions)) != len(actions):
        raise ValueError("duplicate state or action")
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("budget must be a nonnegative integer or None")
    domain = set(states)
    if any(x not in projection for x in states):
        return Result("unknown", 0, ("missing projection",))
    visited = {}
    count = 0
    for x in states:
        for act in actions:
            if budget is not None and count >= budget:
                return Result("unknown", count, ("budget", x, act))
            if (x, act) not in transitions:
                return Result("unknown", count, ("missing", x, act))
            obs, y = transitions[x, act]
            if y not in domain:
                return Result("unknown", count, ("outside", x, act, y))
            count += 1
            key, value = (projection[x], act), (obs, projection[y])
            first, ref = visited.setdefault(key, (x, value))
            if ref != value:
                return Result("conflict", count, (first, x, act, ref, value))
    return Result("pass", count, coarse=tuple((key, v) for key, (_, v) in visited.items()))


STATES = ((0, 1), (0, 0), (1, 0))
ACTIONS = ("open", "unlock")


def door():
    table = {(x, u): ("reject", x) for x in STATES for u in ACTIONS}
    table[((0, 1), "unlock")] = ("ok", (0, 0))
    table[((0, 0), "open")] = ("ok", (1, 0))
    return table


def run():
    examples = {}
    for label, proj, budget in (
        ("opening_only", {x: x[0] for x in STATES}, None),
        ("full", {x: x for x in STATES}, None),
        ("insufficient_budget", {x: x for x in STATES}, 5),
    ):
        examples[label] = vars(check(STATES, ACTIONS, proj, door(), budget))
    return examples


if __name__ == "__main__":
    print(dumps(run(), indent=2))
