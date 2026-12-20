"""Chapter 51. Exact cost shares, conservative delayed feedback and ordered matching."""
from fractions import Fraction
from collections import defaultdict


def shares(parts):
    pairs = tuple(sorted(parts.items()))
    if any(not key or type(v) is not int or v < 0 for key, v in pairs):
        raise ValueError("weights are nonnegative integer percentages")
    if sum(v for _, v in pairs) > 100:
        raise ValueError("excess allocation")
    return pairs


class Ledger:
    def __init__(self):
        self.actions = {}
        self.feedback = {}
        self.cost = defaultdict(Fraction)
        self.credit = defaultdict(Fraction)

    def post(self, key, t, cost, split):
        if not key or type(t) is not int or type(cost) is not int or min(t, cost) < 0:
            raise ValueError("action")
        weights = shares(split)
        if sum(v for _, v in weights) != 100:
            raise ValueError("cost needs explicit public share")
        record = (t, cost, weights)
        if key in self.actions:
            if self.actions[key] != record:
                raise ValueError("action conflict")
            return False
        self.actions[key] = record
        for goal, v in weights:
            self.cost[goal] += Fraction(cost * v, 100)
        return True

    def verify(self, receipt, key, arrival, value, links):
        if (not receipt or type(arrival) is not int or type(value) is not int
                or not key or "unknown" in links):
            raise ValueError("feedback")
        candidates = shares(links)
        record = (key, value, candidates)
        if receipt in self.feedback:
            if self.feedback[receipt][0] != record:
                raise ValueError("feedback conflict")
            return False
        when = self.actions[key][0]  # unknown action remains unposted
        if arrival < when:
            raise ValueError("feedback before action")
        self.feedback[receipt] = (record, arrival)
        for name, v in candidates:
            self.credit[name] += Fraction(value * v, 100)
        self.credit["unknown"] += Fraction(value * (100 - sum(v for _, v in candidates)), 100)
        return True


def event_loss(expected, actual, miss=3, extra=2):
    """Intervals [a,b], tokens (t, name). Same modality in required order."""
    expected, actual = tuple(expected), tuple(actual)
    if (any(type(x) is not int or x < 0 for x in (miss, extra))
            or any(type(t) is not int for t, _ in actual)
            or any(type(a) is not int or type(b) is not int or a > b for a,b,_ in expected)
            or any(x[0] > y[0] for x,y in zip(actual,actual[1:]))):
        raise ValueError("costs, times or ordering")
    old = [extra*j for j in range(len(actual)+1)]
    for i, (a,b,label) in enumerate(expected,1):
        row = [i*miss]
        for j, (t,name) in enumerate(actual,1):
            value = min(old[j] + miss, row[-1] + extra)
            if name == label and a <= t <= b:
                value = min(value, old[j-1])
            row.append(value)
        old = row
    return old[-1]


if __name__ == '__main__':
    book = Ledger()
    book.post('map', 0, 8, {'public':25,'stop':50,'photo':25})
    book.post('brake', 2, 4, {'stop':75,'photo':25})
    book.post('image', 4, 3, {'photo':100})
    book.verify('r1', 'brake', 12, 10, {'pose':50, 'gate':30})
    print(dict(book.cost), dict(book.credit))
    print(event_loss([(1,3,'stop'), (6,8,'report')], [(2,'stop'),(3,'stop'),(9,'report')]))
