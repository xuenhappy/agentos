"""Read-only KRA input, one simulated actuator and independent readback."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Snapshot:
    event: int
    revision: int
    session: int
    position: int
    desired: int
    ceiling: int
    external_position: int
    external_velocity: int
    deadline: int


@dataclass(frozen=True)
class Packet:
    origin: tuple
    target_self: int
    predicted_external: int
    baseline: int
    expires: int


@dataclass(frozen=True)
class Receipt:
    origin: tuple
    action: int
    tick: int
    applied: int
    writer: str
    predicted: int | None


@dataclass(frozen=True)
class Reading:
    session: int
    action: int
    sampled: int
    source: str
    position: int


def key(s):
    return (s.session, s.event, s.revision)


def kra(s: Snapshot):
    if not isinstance(s, Snapshot):
        raise TypeError("workspace snapshot required")
    if s.ceiling < 0 or s.desired < s.position:
        raise ValueError("forward-only simulator")
    return Packet(key(s), s.desired, s.external_position + s.external_velocity,
                  min(s.ceiling, s.desired-s.position), s.deadline)


def step(s, packet, tick, action, *, stop=False, limit=4):
    if stop:
        return Receipt(key(s), action, tick, 0, "protect", None)
    if packet is None or key(s) != packet.origin or tick >= packet.expires:
        return None
    permitted = range(min(s.ceiling, limit)+1)
    if not permitted:
        return None
    cost = lambda u: (s.position+u-packet.target_self)**2 + (u-packet.baseline)**2
    applied = min(permitted, key=cost)
    return Receipt(key(s), action, tick, applied, "local", s.position+applied)


def check(s, r, obs):
    if r is None:
        return "no command"
    if (key(s) != r.origin or not obs or obs.session != s.session or
            obs.action != r.action or obs.sampled <= r.tick or obs.source != "observed"):
        return "pending"
    if r.writer == "protect":
        return "protected", obs.position-s.position
    residual = obs.position-r.predicted
    return ("reached" if obs.position == s.desired else "open"), residual


S = Snapshot(92, 7, 3, 10, 16, 6, 40, -2, 150)
O = Reading(3, 17, 132, "observed", 13)


if __name__ == "__main__":
    p = kra(S)
    r = step(S, p, 120, 17)
    print(p, r, sep="\n")
    print(check(S, r, O), check(S, r, replace(O, source="predicted")))
    print(step(S, p, 150, 17))
    print(check(S, step(S, None, 120, 17, stop=True), replace(O, position=11)))
