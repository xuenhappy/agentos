"""Ch. 30. Synthetic scalar flow and ordered governance events, entirely in memory."""
import json
import math
from dataclasses import dataclass, replace, asdict

PRIORITY = {"trip": 0, "revoke": 1, "mark_clear": 2, "resume": 3,
            "install": 4, "goal": 5}
TARGET = {"normal": 1.0, "protected": 0.0, "restricted": 0.25}


@dataclass(frozen=True)
class State:
    t: int = 0
    x: float = 0.0
    mode: str = "normal"
    permit: bool = True
    skill: int = 1
    active: bool = False
    clear_since: int | None = None
    last: int = 0

    def __post_init__(self):
        if (any(type(v) is not int or v < 0 for v in (self.t, self.skill, self.last))
                or not self.skill or self.mode not in TARGET
                or type(self.x) not in (int, float) or not 0 <= self.x <= 1
                or type(self.permit) is not bool or type(self.active) is not bool):
            raise ValueError("snapshot")
        if self.clear_since is not None and (
                self.mode != "protected" or type(self.clear_since) is not int
                or not 0 <= self.clear_since <= self.t):
            raise ValueError("clear time")
        if (self.mode != "normal" and (self.permit or self.active)) or (
                self.active and not self.permit):
            raise ValueError("privilege invariant")


def flow(s, end, tau=2.0):
    if type(end) is not int or end < s.t or not math.isfinite(tau) or tau <= 0:
        raise ValueError("time")
    b = TARGET[s.mode]
    x = s.x + (b - s.x) * (-math.expm1(-(end - s.t) / tau))
    return replace(s, t=end, x=x)


@dataclass(frozen=True)
class Event:
    t: int
    seq: int
    kind: str
    value: int = 0


def jump(s, e):
    # Sequence numbers come from a sealed log ordered by timestamp and priority.
    if type(e.seq) is not int or e.seq != s.last + 1 or e.t != s.t:
        raise ValueError("missing, duplicate or misaligned event")
    s = replace(s, last=e.seq)
    if e.kind == "trip":
        return replace(s, mode="protected", active=False, permit=False, clear_since=None), "trip"
    if e.kind == "revoke":
        mode = "protected" if s.mode == "protected" else "restricted"
        return replace(s, mode=mode, active=False, permit=False), "revoked"
    if e.kind == "mark_clear" and s.mode == "protected" and s.clear_since is None:
        return replace(s, clear_since=s.t), "observing"
    if (e.kind == "resume" and s.mode == "protected" and s.clear_since is not None
            and s.t - s.clear_since >= 3):
        return replace(s, mode="restricted", clear_since=None), "restricted"
    if e.kind == "install" and s.permit and type(e.value) is int and e.value == s.skill+1:
        return replace(s, skill=e.value), "installed"
    if e.kind == "goal" and s.permit and not s.active:
        return replace(s, active=True), "active"
    return s, "denied"


def replay(s, rows, end):
    rows = list(rows)
    if any(e.kind not in PRIORITY or type(e.t) is not int for e in rows):
        raise ValueError("invalid event")
    trace = []
    for e in sorted(rows, key=lambda z:(z.t, PRIORITY[z.kind], z.seq)):
        s, status = jump(flow(s,e.t), e)
        trace.append((e.seq, e.t, e.kind, status, s.x))
    return flow(s, end), trace


def save(s):
    return json.dumps(asdict(s), allow_nan=False, sort_keys=True)


def restore(blob):
    record = json.loads(blob)
    if not isinstance(record, dict) or record.keys() != State.__dataclass_fields__.keys():
        raise ValueError("missing field")
    return State(**record)


SCENARIO = (Event(1,1,"goal"), Event(2,2,"install",2),
            Event(4,4,"install",3), Event(4,3,"trip"), Event(5,5,"mark_clear"),
            Event(6,6,"resume"), Event(8,7,"resume"), Event(9,8,"goal"))


def run():
    full, trace = replay(State(), SCENARIO, 10)
    first, _ = replay(State(), SCENARIO[:4], 4)
    tail, _ = replay(restore(save(first)), SCENARIO[4:], 10)
    return dict(trace=trace, end=asdict(full), resumed_matches=(tail == full))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
