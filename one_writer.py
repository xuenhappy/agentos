"""Ch. 28. One local authoritative database. No network, devices or authentication."""
from dataclasses import dataclass
import sqlite3
import tempfile
from pathlib import Path


@dataclass(frozen=True)
class Proposal:
    owner: str
    key: str
    base: int
    request: str


def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=2)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS head(
            owner TEXT PRIMARY KEY, version INTEGER NOT NULL, epoch INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS event(
            owner TEXT, key TEXT, base INTEGER, request TEXT, version INTEGER,
            PRIMARY KEY(owner,key), UNIQUE(owner,version));
        CREATE TABLE IF NOT EXISTS outbox(
            owner TEXT, key TEXT, request TEXT, status TEXT, PRIMARY KEY(owner,key));
        INSERT OR IGNORE INTO head VALUES('A',7,1);
    """)
    return db


def commit(db, epoch, p, fail=False):
    if not isinstance(p.key, str) or not p.key or type(p.base) is not int:
        raise ValueError("invalid proposal")
    if type(epoch) is not int or p.request not in ("upper", "lower"):
        raise ValueError("invalid action or epoch")
    db.execute("BEGIN IMMEDIATE")
    try:
        row = db.execute("SELECT version,epoch FROM head WHERE owner=?", (p.owner,)).fetchone()
        if row is None or row[1] != epoch:
            raise PermissionError("fenced")
        old = db.execute("SELECT base,request,version FROM event WHERE owner=? AND key=?",
                         (p.owner, p.key)).fetchone()
        if old is not None:
            if old[:2] != (p.base, p.request):
                raise ValueError("conflicting key")
            result = "repeat", old[2]
        elif row[0] != p.base:
            result = "stale", row[0]
        else:
            version = p.base + 1
            db.execute("UPDATE head SET version=? WHERE owner=?", (version, p.owner))
            db.execute("INSERT INTO event VALUES(?,?,?,?,?)",
                       (p.owner, p.key, p.base, p.request, version))
            if fail:
                raise RuntimeError("injected before outbox")
            db.execute("INSERT INTO outbox VALUES(?,?,?,'pending')",
                       (p.owner, p.key, p.request))
            result = "accepted", version
        db.execute("COMMIT")
        return result
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def takeover(db, old):
    """Assume a previously authorized supervisor issued this transition."""
    if type(old) is not int:
        raise ValueError("epoch")
    changed = db.execute("UPDATE head SET epoch=epoch+1 WHERE owner='A' AND epoch=?", (old,))
    if changed.rowcount != 1:
        raise PermissionError("stale supervisor")
    return old + 1


def run():
    with tempfile.TemporaryDirectory() as t:
        path = Path(t) / "state.sqlite"
        db = connect(path)
        a = Proposal("A", "a", 7, "upper")
        b = Proposal("A", "b", 7, "lower")
        try:
            rows = [commit(db, 1, a), commit(db, 1, b)]
        finally:
            db.close()
        db = connect(path)
        try:
            epoch = takeover(db, 1)
            rows.append(commit(db, epoch, a))
            rows.append(commit(db, epoch, Proposal("A", "c", 8, "lower")))
            return rows, db.execute("SELECT key,status FROM outbox ORDER BY key").fetchall()
        finally:
            db.close()


if __name__ == "__main__":
    print(run())
