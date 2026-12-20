"""Chapter 41. Exact finite-state summaries, with deadline-limited repair."""
from dataclasses import dataclass
from collections import deque
from itertools import product, combinations
import json

EVENTS = ("idle", "change", "calibrate", "alarm", "clear")
BITS = ("pending", "alarm")


@dataclass(frozen=True)
class Snapshot:
    pending: bool = False
    alarm: bool = False

    def __post_init__(self):
        if type(self.pending) is not bool or type(self.alarm) is not bool:
            raise ValueError("two binary fields required")

    def advance(self, event):
        if event not in EVENTS:
            raise ValueError("unknown event")
        dirty = True if event == "change" else False if event == "calibrate" else self.pending
        alarm = True if event == "alarm" else False if event == "clear" else self.alarm
        return Snapshot(dirty, alarm)

    def answers(self):
        return ("inspect" if self.pending else "ready", "halt" if self.alarm else "free")


def replay(events):
    x = Snapshot()
    for event in events:
        x = x.advance(event)
    return x


def counterexample(last):
    if type(last) is not int or last < 0:
        raise ValueError("nonnegative suffix size required")
    x = ["change"] + ["idle"]*last
    y = ["idle"] + ["idle"]*last
    return {"left": x, "right": y,
            "labels": [replay(x).answers()[0], replay(y).answers()[0]]}


def min_fields(questions, budget):
    """Optimize exact service of a fixed question family on all reachable states."""
    if type(budget) is not int or budget < 0:
        raise ValueError("nonnegative bit budget required")
    questions = tuple(questions)
    if any(type(q) is not int or q not in (0,1) for q in questions):
        raise ValueError("bad question")
    todo = deque([Snapshot()])
    histories = {Snapshot(): []}
    while todo:
        x = todo.popleft()
        for event in EVENTS:
            y = x.advance(event)
            if y not in histories:
                histories[y] = histories[x]+[event]
                todo.append(y)
    rows = []
    for count in range(min(budget, len(BITS))+1):
        for fields in combinations(BITS, count):
            index = {}
            for x, h in histories.items():
                code = tuple(getattr(x, field) for field in fields)
                answers = tuple(x.answers()[q] for q in questions)
                if code in index and index[code][1] != answers:
                    rows.append([list(fields),index[code][0],h])
                    break
                index[code] = (h, answers)
            else:
                return {"fields":list(fields), "conflicts":rows}
    return {"fields":None, "conflicts":rows}


def select_query(x, question, now, deadline, local, arrival=None):
    """A query known before encoding. The caller attests the snapshot's validity."""
    if question not in BITS or local not in BITS:
        raise ValueError("unknown field")
    for v in (now, deadline, arrival):
        if v is not None and (type(v) is not int or v < 0):
            raise ValueError("invalid timestamp")
    if now is None or deadline is None or (arrival is not None and arrival < now):
        raise ValueError("inconsistent timestamp")
    if now > deadline:
        return "expired"
    if question != local and (arrival is None or arrival > deadline):
        return "unknown"
    return x.answers()[BITS.index(question)]


def demo():
    x = replay(["change","idle","idle"])
    return {"suffix":counterexample(3), "q0":min_fields([0],1),
            "both_1":min_fields([0,1],1), "both_2":min_fields([0,1],2),
            "repair":[select_query(x,"pending",10,14,"alarm",v)
                      for v in (None,14,15)]}


if __name__ == "__main__":
    print(json.dumps(demo(),indent=2))
