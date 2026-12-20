"""Chapter 49. Physical-time smoothing, dependency checks and simulated submissions."""
from dataclasses import dataclass
from math import expm1, isfinite
from kernel import Workspace


def relax(x, target, dt, tau):
    if not all(map(isfinite, (x, target, dt, tau))) or dt < 0 or tau <= 0:
        raise ValueError("invalid state or time")
    a = -expm1(-dt / tau)
    return (1 - a) * x + a * target


@dataclass(frozen=True)
class Gate:
    armed: bool = True
    last: int | None = None
    version: int = -1
    count: int = 0
    clock: int = -1
    seen: int = -1

    def sample(self, t, revision, score, *, need=True, proof=True, authorized=True,
               free=True, deadline=100, reserve=0, gap=2, limit=8):
        """Ticks are nonnegative integers. No retries after the whole window expires."""
        ticks = (t, revision, deadline, reserve, gap, limit)
        if (any(type(v) is not int or v < 0 for v in ticks) or gap == 0
                or t < self.clock or not 0 <= score <= 1):
            raise ValueError("clock, score or limits")
        if revision <= self.version or revision < self.seen:
            return Gate(self.armed, self.last, self.version, self.count, t, self.seen), "old"
        arm = self.armed or score <= .2
        hold = Gate(arm, self.last, self.version, self.count, t, revision)
        if t + reserve > deadline:
            return hold, "expired"
        if not need or not arm or score < .4:
            return hold, "quiet"
        if not authorized:
            return hold, "denied"
        if not proof:
            return hold, "pending"
        if self.count >= limit:
            return hold, "exhausted"
        if not free or self.last is not None and t - self.last < gap:
            return hold, "wait"
        return Gate(False, t, revision, self.count + 1, t, revision), "emit"


def trace():
    workspace = Workspace([[(1, 1)], [(0, 1)]])
    gate = Gate()
    for k in range(1, 17):
        callbacks = workspace.tick((int(k <= 5 or k >= 13), 0))
        gate, outcome = gate.sample(k, k, max(workspace.z))
        yield k, workspace.z, callbacks, outcome


if __name__ == "__main__":
    for row in trace():
        print(*row)
