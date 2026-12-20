"""One synchronous pass on a sparse, directed incidence graph (Chapter 87).

Amounts are nonnegative integer or rational points, one channel and sign at
a time. A missing row reserves the full balance. All row coefficients are
integer or Fraction objects so that the accounting identity is exact.
"""
from collections import defaultdict
from fractions import Fraction
from typing import NamedTuple

class Ledger(NamedTuple):
    paid: dict
    node_reserve: dict
    edge_reserve: dict


def _amount(value):
    if type(value) not in (int, Fraction) or value < 0:
        raise ValueError("use a nonnegative integer or Fraction")
    return Fraction(value)


def _spread(balance, rows):
    coefficients = {}
    for source, targets in rows.items():
        row = {k: _amount(v) for k,v in targets.items()}
        if sum(row.values()) > 1:
            raise ValueError("row total exceeds 1")
        coefficients[source] = row
    out = defaultdict(Fraction)
    reserve = {}
    for source, initial in balance.items():
        initial = _amount(initial)
        left = initial
        for dest, ratio in coefficients.get(source, {}).items():
            flow = initial * ratio
            out[dest] += flow
            left -= flow
        if left:
            reserve[source] = left
    return dict(out), reserve


def route(balance, to_edges, to_members):
    amounts, node_reserve = _spread(balance, to_edges)
    paid, edge_reserve = _spread(amounts, to_members)
    return Ledger(paid, node_reserve, edge_reserve)
