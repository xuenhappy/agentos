"""Chapter 42: event-time replay, measured in slots and tenths of work."""
from dataclasses import dataclass
from itertools import product
import json
from kernel import Job, schedule

@dataclass(frozen=True)
class Request:
    key: str                  # operation and immutable evidence revision
    start: int                # slot of admission
    due: int                  # last on-time completion slot (inclusive)
    weight: int

@dataclass(frozen=True)
class Receipt:
    key: str
    slot: int
    grade: int                # externally graded, 0 to 10

def natural(x):
    return type(x) is int and x >= 0

def replay(requests, receipts, horizon, threshold=8):
    """Slots [0,horizon). Deadlines are soft; a late result may still retire debt."""
    if not natural(horizon) or not horizon or not natural(threshold) or threshold > 10:
        raise ValueError("horizon or threshold")
    work = {}
    rows = [dict(slot=i, arrivals=0, retired=0, tenths=0, timely=0,
                 rejected=0, duplicate=0) for i in range(horizon)]
    for r in requests:
        if (not r.key or r.key in work or not all(map(natural, (r.start,r.due,r.weight)))
                or r.weight == 0 or r.start > r.due or r.start >= horizon):
            raise ValueError("request")
        work[r.key] = r
        rows[r.start]["arrivals"] += r.weight
    done = set()
    for result in sorted(receipts, key=lambda x: x.slot):
        r = work.get(result.key)
        if (r is None or not natural(result.slot) or not r.start <= result.slot < horizon
                or not natural(result.grade) or result.grade > 10):
            raise ValueError("receipt")
        row = rows[result.slot]
        if result.key in done:
            row["duplicate"] += 1
        elif result.grade < threshold:
            row["rejected"] += 1
        else:
            done.add(r.key)
            row["retired"] += r.weight
            row["tenths"] += r.weight * result.grade
            if result.slot <= r.due:
                row["timely"] += r.weight * result.grade
    debt = 0
    for row in rows:
        debt += row["arrivals"] - row["retired"]
        row["debt"] = debt
    return rows

def debt(arrivals, capacities):
    if len(arrivals) != len(capacities):
        raise ValueError("different time axes")
    value, result = 0, []
    for a, s in zip(arrivals, capacities):
        if not natural(a) or not natural(s):
            raise ValueError("volume")
        value = max(0, value + a - s)
        result.append(value)
    return result

JOBS = (Job("essential",(1,1,1),2,True), Job("map",(3,4,4),8),
        Job("contact",(2,2,2),5), Job("margin",(2,2,2),5))

def demo():
    rows = replay([Request("A",0,1,2), Request("B",0,0,3), Request("C",1,2,1)],
                  [Receipt("A",0,7), Receipt("B",1,9), Receipt("B",2,10),
                   Receipt("A",1,8)], 3)
    return {"slots":rows,"tenths":sum(r["tenths"] for r in rows),
            "timely":sum(r["timely"] for r in rows),
            "burst":debt([8,0,0,0,0], [2]*5),
            "flat":debt([2,2,2,1,1], [2]*5),
            "best":schedule(JOBS,(5,5,5)),
            "broader":schedule(JOBS,(9,5,5)),
            "shared_feasible":[p for p in product(range(6),repeat=2)
                               if sum(p) + 2 <= 8]}

if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
