"""A single-subject event journal. No actual tool calls or device effects."""
import json
import sqlite3
import tempfile
from pathlib import Path


class Kernel:
    def __init__(self, filename):
        self.db = sqlite3.connect(filename)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS head(singleton INTEGER PRIMARY KEY CHECK(singleton=1),
           version INTEGER NOT NULL, goal TEXT NOT NULL, pending TEXT);
        INSERT OR IGNORE INTO head VALUES(1,0,'open',NULL);
        CREATE TABLE IF NOT EXISTS journal(id TEXT PRIMARY KEY, payload TEXT, version INTEGER UNIQUE);
        CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY, status TEXT);
        """)

    def snapshot(self):
        return self.db.execute("SELECT version,goal,pending FROM head").fetchone()

    def apply(self, event, expected, kind, action, *, observed=False, allowed=False,
              interrupt=False):
        if not event or not action:
            raise ValueError("event and action required")
        payload = json.dumps([kind, action, observed])
        with self.db as db:
            db.execute("BEGIN IMMEDIATE")
            prev = db.execute("SELECT payload FROM journal WHERE id=?", (event,)).fetchone()
            if prev:
                if prev[0] != payload:
                    raise ValueError("event id conflict")
                return "duplicate"
            v, goal, pending = self.snapshot()
            if expected != v:
                return "stale"
            if kind == "request":
                if not allowed or goal != "open" or pending is not None:
                    return "refused"
                db.execute("INSERT INTO requests VALUES(?,'unresolved')", (action,))
                pending = action
            elif kind == "confirm":
                if pending != action or not observed:
                    return "unverified"
                db.execute("UPDATE requests SET status='verified' WHERE id=?", (action,))
                pending, goal = None, "closed"
            else:
                raise ValueError("operation")
            db.execute("INSERT INTO journal VALUES(?,?,?)", (event, payload, v+1))
            if interrupt:
                raise InterruptedError("before head update")
            db.execute("UPDATE head SET version=?,goal=?,pending=?", (v+1, goal, pending))
            return "committed"

    def recovery(self):
        return self.db.execute(
            "SELECT id FROM requests WHERE status='unresolved' ORDER BY id").fetchall()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"test.db"
        k = Kernel(path)
        try:
            k.apply("e1", 0, "request", "a1", allowed=True, interrupt=True)
        except InterruptedError:
            print("abort", k.snapshot(), k.recovery())
        print(k.apply("e1", 0, "request", "a1", allowed=True))
        k.db.close()
        k = Kernel(path)
        print("reopen", k.snapshot(), k.recovery())
        print(k.apply("e2", 0, "confirm", "a1", observed=True))
        print(k.apply("e2", 1, "confirm", "a1", observed=True))
        print(k.apply("e2", 1, "confirm", "a1", observed=True))
        print(k.snapshot(), k.recovery())
        k.db.close()
