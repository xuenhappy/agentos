"""Chapter 40. One-window arbitration and a versioned return path."""
from dataclasses import dataclass, replace
import json


def integer(v, least=0):
    if type(v) is not int or v < least:
        raise ValueError("invalid counter")
    return v


def name(v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("missing identifier")
    return v


@dataclass(frozen=True)
class Event:
    key: str
    source: str
    cost: int
    deadline: int
    loss: int
    wait: int = 0


def select(inbox, now, limit, protected):
    """Events are independent complete bundles. Deadline is latest start."""
    integer(limit)
    integer(now)
    for k, v in protected.items():
        name(k)
        integer(v)
    if sum(protected.values()) > limit:
        raise ValueError("overcommitted guarantees")
    status, eligible = {}, []
    for e in inbox:
        name(e.key)
        name(e.source)
        integer(e.cost, 1)
        for x in (e.deadline, e.loss, e.wait):
            integer(x)
        if e.key in status:
            raise ValueError("duplicate event")
        if now > e.deadline:
            status[e.key] = "expired"
        elif e.cost > limit:
            status[e.key] = "impossible"
        else:
            status[e.key] = "waiting"
            eligible.append(e)
    order = sorted(eligible, key=lambda e: (e.deadline, -e.wait, -e.loss, e.key))
    left = limit
    slots = dict(protected)
    accepted = []
    for phase in ("base", "pool"):
        for e in order:
            if status[e.key] != "waiting":
                continue
            if phase == "base":
                if slots.get(e.source, 0) < e.cost:
                    continue
                slots[e.source] -= e.cost
            if e.cost > left:
                continue
            left -= e.cost
            status[e.key] = phase
            accepted.append(e.key)
    carry = [replace(e, wait=e.wait+1) for e in order if status[e.key] == "waiting"]
    return {"chosen": accepted, "status": status, "left": left}, carry


@dataclass(frozen=True)
class Pending:
    thread: str
    revision: int
    action: str
    instance: str
    issued: int
    until: int
    verifier: str
    expected: int
    status: str = "pending"
    observed: int | None = None
    measured: int | None = None

    def __post_init__(self):
        for x in (self.thread,self.action,self.instance,self.verifier):
            name(x)
        integer(self.revision)
        integer(self.issued)
        integer(self.until,self.issued)
        integer(self.expected)
        if self.status not in ("pending","closed","revise"):
            raise ValueError("invalid status")
        if self.status == "pending":
            if self.observed is not None or self.measured is not None:
                raise ValueError("unexpected receipt")
        else:
            integer(self.observed)
            if integer(self.measured, self.issued) > self.until:
                raise ValueError("out of window")
            if (self.observed == self.expected) != (self.status == "closed"):
                raise ValueError("bad verdict")


@dataclass(frozen=True)
class Receipt:
    thread: str
    revision: int
    action: str
    instance: str
    source: str
    measured: int
    received: int
    value: int
    kind: str = "observed"


def receive(p, r):
    integer(r.measured)
    integer(r.received, r.measured)
    integer(r.revision)
    integer(r.value)
    for x in (r.thread,r.action,r.instance,r.source):
        name(x)
    if (p.thread,p.revision,p.action,p.instance) != (
            r.thread,r.revision,r.action,r.instance):
        return p, "other"
    if r.source != p.verifier or r.kind != "observed":
        return p, "unverified"
    if not p.issued <= r.measured <= p.until or r.received > p.until:
        return p, "audit_only"
    if p.status != "pending":
        same = (r.value,r.measured) == (p.observed,p.measured)
        return p, "duplicate" if same else "conflict"
    status = "closed" if r.value == p.expected else "revise"
    return replace(p, status=status, observed=r.value, measured=r.measured), status


def demo():
    inbox = [Event("A","body",3,12,8), Event("B","history",2,13,5),
             Event("C","tool",5,10,9), Event("D","self",2,11,7),
             Event("E","tool",9,14,7), Event("F","history",1,9,8)]
    r, waiting = select(inbox, 10, 8, {"body":3,"history":2})
    p = Pending("level",2,"check","plate-B",10,16,"meter",52)
    observed = Receipt("level",2,"check","plate-B","meter",12,14,52)
    arrivals = [replace(observed,kind="predicted"),replace(observed,revision=1),
                observed, observed, replace(observed,value=50)]
    records = []
    for event in arrivals:
        p, verdict = receive(p,event)
        records.append([verdict,p.status])
    return {"window":r,"carried":[[e.key,e.wait] for e in waiting],"returns":records}


if __name__ == "__main__":
    print(json.dumps(demo(),indent=2))
