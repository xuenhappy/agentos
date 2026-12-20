"""Ch. 29. Synthetic queue. Paired replay with fixed, exogenous arrivals and service."""
from dataclasses import dataclass
from math import isfinite
from itertools import product
import json


@dataclass(frozen=True)
class Report:
    event: str
    measured: int
    arrived: int
    expires: int
    version: int
    queue: int
    source: str = "meter"


def classify(packet, now, version):
    fields = (packet.measured, packet.arrived, packet.expires, packet.version,
              packet.queue, now, version)
    if not packet.event or any(type(x) is not int or x < 0 for x in fields):
        raise ValueError("invalid field")
    if packet.source != "meter":
        raise PermissionError("unrecognized source")
    if not (packet.measured <= packet.arrived <= now and packet.measured < packet.expires):
        raise ValueError("clock or validity")
    if now >= packet.expires or packet.version != version:
        return "evidence"
    return "current"


def replay(q=8, arrivals=2, service=5, loss=0.0, transfer=0.0):
    if any(type(x) is not int or x < 0 for x in (q, arrivals, service)):
        raise ValueError("nonnegative integer loads")
    if any(not isfinite(x) or x < 0 for x in (loss, transfer)):
        raise ValueError("cost")
    def outcome(s, o):
        tail = max(0, q + arrivals - service - 3*s - 4*o)
        return tail, -tail - s*loss - o*transfer
    table = {f"{s}{o}": outcome(s, o) for s, o in product((0, 1), repeat=2)}
    v00, v01, v10, v11 = [v for tail, v in table.values()]
    return dict(tail={k: t for k, (t,v) in table.items()}, total=v11-v00,
                shrink=((v10-v00)+(v11-v01))/2,
                offload=((v01-v00)+(v11-v10))/2)


def learn(table, applied, event, ver, credit, eta=0.1):
    """One serialized, in-memory update of two preference scores, with a fixed policy version."""
    if not isinstance(event, str) or not event or type(ver) is not int or ver < 0:
        raise ValueError("event/version")
    contribution = (credit["shrink"], credit["offload"])
    if not (isfinite(eta) and 0 < eta <= 1 and all(isfinite(x) for x in contribution)):
        raise ValueError("invalid update")
    key = (event, ver)
    if key in applied:
        if applied[key] != contribution:
            raise ValueError("changed outcome, explicit revision required")
        return "repeat"
    if ver != table["version"]:
        return "review"
    a, b = (max(-1.0, min(1.0, table[k]+eta*c))
            for k, c in zip(("shrink", "offload"), contribution))
    table.update(shrink=a, offload=b)
    applied[key] = contribution
    return "applied"


def run():
    events = {}
    weights = {"version": 7, "shrink": 0.0, "offload": 0.0}
    full = replay(loss=2.5, transfer=1)
    applied = [learn(weights, events, "e1", 7, full) for _ in range(2)]
    late = Report("e1", 10, 15, 12, 7, 8)
    return dict(queue_only=replay(), with_costs=full, external=replay(arrivals=0,service=10),
                late=classify(late,15,7), writes=applied, weights=weights)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
