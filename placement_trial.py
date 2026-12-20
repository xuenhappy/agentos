"""Matched replay for a bounded synthetic choice, no external actions."""
import json
from itertools import product

HISTORY = tuple((k, wet, left, int(wet != left))
                for k, (wet, left) in enumerate(product((0, 1), repeat=2)))
KINDS = ("explicit", "cache", "history", "shuffled", "relation")
LIMIT = 5
BUDGET = 80


def run(kind, delay=0, copies=1):
    if kind not in KINDS or type(delay) != int or delay < 0:
        raise ValueError("arm or latency")
    if type(copies) != int or copies < 1:
        raise ValueError("positive number of blocks required")
    ring = {k: y for k, w, l, y in HISTORY}
    pairs = {(w, l): y for k, w, l, y in HISTORY}
    if kind == "shuffled":
        labels = list(pairs.values())
        pairs = dict(zip(pairs, labels[1:] + labels[:1]))
    prep = 8 if kind in ("relation", "shuffled") else 0
    records = []
    for repeat in range(copies):
        for new in (False, True):
            for k, wet, left, truth in HISTORY:
                site = k + (4 * (repeat + 1) if new else 0)
                hit = False
                if kind == "cache" and site in ring:
                    choice, cost, hit = ring[site], 1, True
                elif kind in ("relation", "shuffled"):
                    choice, cost = pairs[wet, left], 1
                elif kind == "history":
                    choice = next(y for _, w, l, y in HISTORY if (w, l) == (wet, left))
                    cost = 3
                else:
                    choice, cost = int(wet != left), 3
                # Common control and recording cost, followed by a receipt.
                elapsed = 1 + cost + 1 + delay
                matched = choice == truth
                records.append({"site": site, "new": new, "choice": choice,
                                "hit": hit, "elapsed": elapsed,
                                "matched": matched, "ok": matched and elapsed <= LIMIT})
    spent = prep + sum(r["elapsed"] for r in records)
    total = len(records)
    good = sum(r["ok"] for r in records)
    return {"arm": kind, "delay": delay, "prep": prep, "spent": spent,
            "within_budget": spent <= BUDGET * copies,
            "correct": sum(r["matched"] for r in records), "hits": sum(r["hit"] for r in records),
            "on_time_correct": good, "bad": total-good,
            "new_good": sum(r["ok"] and r["new"] for r in records),
            "gain": 10 * good - spent, "rows": records}


def demonstration():
    return [{k: v for k, v in run(arm, delay).items() if k != "rows"}
            for delay in (0, 1, 3) for arm in KINDS]


if __name__ == "__main__":
    print(json.dumps(demonstration(), indent=2))
