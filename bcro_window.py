"""Two-phase Bellman backup for chapter 73. Each edge consumes one clock tick.

This is a table model, not a controller for a real machine. State labels must
include the observation and obligation information required for the next move.
"""
from dataclasses import dataclass
from fractions import Fraction
import json


@dataclass(frozen=True)
class Event:
    name: str
    cost: int
    branches: tuple   # (probability, next observable state, net return)
    allowed: bool = True

    def __post_init__(self):
        if not isinstance(self.cost, int) or self.cost < 0:
            raise ValueError("invalid physical charge")
        if (any(p <= 0 or not isinstance(p, (int, Fraction)) for p, _, _ in self.branches)
                or sum(p for p, _, _ in self.branches) != 1):
            raise ValueError("positive rational probabilities must sum to one")


def solve(layers, accepted, initial, budget, peak):
    """Hard obligations hold in every supported branch. Maximize expected return.

    No impulse at the deadline. An unavailable suffix is different from a
    feasible suffix with negative value. Ties use the first action in the list.
    """
    if any(not isinstance(k, int) or k < 0 for k in (budget, peak)):
        raise ValueError("integer limits required")
    future = {(s, b): Fraction(0) for s in accepted for b in range(budget + 1)}
    table = {}
    for t in reversed(range(len(layers))):
        current = {}
        for s, choices in layers[t].items():
            for b in range(budget + 1):
                best = chosen = None
                rejected = []
                for edge in choices:
                    if not edge.allowed:
                        rejected.append([edge.name, 'forbidden'])
                        continue
                    if edge.cost > min(b, peak):
                        rejected.append([edge.name, 'resource'])
                        continue
                    value = Fraction(0)
                    for p, dest, net in edge.branches:
                        tail = future.get((dest, b - edge.cost))
                        if tail is None:
                            rejected.append([edge.name, 'no admissible continuation: ' + dest])
                            break
                        value += p * (net + tail)
                    else:
                        if best is None or value > best:
                            best, chosen = value, edge.name
                if best is not None:
                    current[s, b] = best
                table[t, s, b] = {'decision': chosen,
                                  'value': str(best) if best is not None else None,
                                  'excluded': rejected or ([] if choices else [['-', 'no event']])}
        future = current
    result = future.get((initial, budget))
    return result, table


def demo():
    one = lambda name, q, dest, net: Event(name, q, ((1, dest, net),))
    layers = [
        {'ready': [one('send', 1, 'sent', 7),
                   one('observe', 2, 'improved', 0),
                   Event('change_setting', 1, ((1, 'sent', 999),), False)]},
        {'sent': [Event('review', 2, ((Fraction(3, 4), 'closed', 2),
                                       (Fraction(1, 4), 'closed', -2))),
                  one('archive_receipt', 1, 'closed', 0)],
         'improved': [one('send_late', 1, 'closed', 5)]}
    ]
    report = {}
    for budget in (3, 2, 1):
        value, records = solve(layers, {'closed'}, 'ready', budget, 2)
        report[str(budget)] = {
            'feasible': value is not None,
            'initial': records[0, 'ready', budget],
            'after_send': records[1, 'sent', budget - 1]
        }
    return report


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
