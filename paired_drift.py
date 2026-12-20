"""Joint adaptation on matched probes with a separately measured output."""
from dataclasses import dataclass, replace
from itertools import product
from math import isfinite


@dataclass(frozen=True)
class Version:
    K: float = 1.
    A: float = 1.
    B: float = 1.


def readback(v, gain):
    """Scalar one-metre probe with a known simulator gain."""
    return v.K * v.A * v.B * gain


def contrasts(old, new, gain):
    values = {}
    for mask in product((0, 1), repeat=3):
        v = Version(*(getattr((old, new)[bit], name) for bit, name in zip(mask, "KAB")))
        values[mask] = readback(v, gain) - 1.
    return values


def train(rounds=5, actors="KAB", step=.8):
    v = Version()
    ys = []
    for _ in range(rounds):
        residual = sum(getattr(v, i) - 1 for i in "KAB") - 1.
        ys.append(residual)
        v = replace(v, **{key: getattr(v, key) - step*residual for key in actors})
    return ys


def approve(old, new, actor, budget, gain, held_gain, *, observed=True):
    if not observed:
        return "pending"
    if actor not in ("K", "A", "B"):
        return "owner"
    pairs = [getattr(v, i) for i in "KAB" for v in (old, new)]
    if not all(map(isfinite, pairs + [gain, held_gain, budget])):
        return "invalid"
    if [i for i in "KAB" if getattr(old, i) != getattr(new, i)] != [actor]:
        return "scope"
    if abs(getattr(new, actor)-getattr(old, actor)) > budget:
        return "budget"
    error = lambda v, g: abs(readback(v, g)-1.)
    if error(new, held_gain) > error(old, held_gain) + .02:
        return "anchor"
    if error(new, gain) >= error(old, gain):
        return "loss"
    return "accept"


if __name__ == "__main__":
    for actors in ["KAB", "B"]:
        print(actors, [round(r, 4) for r in train(actors=actors)])
    print(contrasts(Version(), Version(A=1.25, B=.8), 1))
    print(approve(Version(), Version(B=1.25), "B", .3, .8, 1))
