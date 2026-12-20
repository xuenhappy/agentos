"""Closed, in-memory diagnostic exercise. No external database input or DDL."""
from contextlib import closing
from dataclasses import asdict, dataclass
import json
import sqlite3

QUERY = "SELECT k, cost FROM jobs WHERE owner=? AND day>=? ORDER BY k"
DOMAIN = (sqlite3.sqlite_version, "jobs-1", QUERY)


@dataclass(frozen=True)
class Event:
    group: str
    domain: tuple
    cohort: int
    rows: int
    verified: bool
    before: int
    after: int
    plans: tuple


def inspect(db, owner, start):
    """Read a fixed query. Count progress callbacks at period one."""
    params = (owner, start)
    plan = [r[3] for r in db.execute("EXPLAIN QUERY PLAN " + QUERY, params)]
    ticks = 0
    def advance():
        nonlocal ticks
        ticks += 1
        return 0
    db.set_progress_handler(advance, 1)
    try:
        rows = db.execute(QUERY, params).fetchall()
    finally:
        db.set_progress_handler(None, 0)
    return rows, ticks, plan


def fixture(group, cohort, start=90, owner=0):
    if not group or cohort <= 0 or not 0 <= owner < cohort or not 0 <= start < 100:
        raise ValueError("invalid fixture")
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE jobs(k INTEGER PRIMARY KEY, owner, day, cost)")
        db.executemany("INSERT INTO jobs VALUES(?, ?, ?, ?)",
                       ((100*w+d, w, d, (w+3*d) % 17)
                        for w in range(cohort) for d in range(100)))
        before, b, p = inspect(db, owner, start)
        db.execute("CREATE INDEX trial ON jobs(owner,day)")
        after, a, q = inspect(db, owner, start)
        return Event(group, DOMAIN, cohort, len(after), before == after, b, a, (p, q))


def supported(fit, test):
    rows = fit + test
    if not fit or not test or len(set(e.group for e in rows)) != len(rows):
        raise ValueError("need distinct event groups in both partitions")
    return all(e.domain == DOMAIN and e.verified and e.rows > 0 and
               e.after < e.before for e in rows)


def advise(accepted, domain, read_permit):
    if not read_permit:
        return "stop"
    if not accepted or domain != DOMAIN:
        return "review"
    return "collect_readonly"


def demonstration():
    fit = [fixture("f1", 2), fixture("f2", 4)]
    test = [fixture("v1", 8, 90, 6), fixture("v2", 12, 90, 1)]
    accepted = supported(fit, test)
    return {"evidence": [asdict(e) for e in fit + test],
            "holdout": [e.group for e in test],
            "accepted": accepted,
            "narrow": advise(accepted, DOMAIN, True),
            "schema_change": advise(accepted, (DOMAIN[0], "jobs-2", QUERY), True),
            "revoked": advise(accepted, DOMAIN, False),
            "broad": asdict(fixture("wide", 1, 0))}


if __name__ == "__main__":
    print(json.dumps(demonstration(), indent=2))

