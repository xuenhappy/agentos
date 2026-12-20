"""Chapter 128. Deterministic single-writer reference, standard library only."""
from contextlib import closing
import json
import math
import random
import sqlite3
from statistics import fmean


def vec(x):
    t = tuple(map(float, x))
    if not t or not all(map(math.isfinite, t)):
        raise ValueError("invalid vector")
    return t


def unit(x):
    t = vec(x)
    norm = math.hypot(*t)
    if not 1e-12 < norm < math.inf:
        raise ValueError("degenerate direction")
    return tuple(v/norm for v in t)


def displacement(states):
    a, b = states[0], states[-1]
    return unit(v-u for u, v in zip(a, b, strict=True))


class Journal:
    """Stable event IDs. Group edges are half-open in the grouping revision."""
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS event(
            id INTEGER PRIMARY KEY, subject TEXT NOT NULL, session TEXT NOT NULL,
            seq INTEGER NOT NULL, fact TEXT NOT NULL, UNIQUE(subject,session,seq));
        CREATE TABLE IF NOT EXISTS note(
            id INTEGER REFERENCES event, revision INTEGER, text TEXT NOT NULL,
            PRIMARY KEY(id,revision));
        CREATE TABLE IF NOT EXISTS embedding(
            id INTEGER REFERENCES event, encoder TEXT, z TEXT NOT NULL,
            PRIMARY KEY(id,encoder));
        CREATE TABLE IF NOT EXISTS macro(
            id INTEGER PRIMARY KEY, created INTEGER, reason TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS member(
            id INTEGER REFERENCES event, grp INTEGER REFERENCES macro,
            since INTEGER NOT NULL, until INTEGER, PRIMARY KEY(id,grp));
        CREATE UNIQUE INDEX IF NOT EXISTS live ON member(id) WHERE until IS NULL;
        """)

    def close(self):
        self.db.close()

    def write(self, key, stamp, states, actions, context):
        states, actions = tuple(map(vec, states)), tuple(map(vec, actions))
        if (not states or len(states) != len(actions)+1 or
                len({len(row) for row in states}) != 1 or
                len({len(row) for row in actions}) > 1 or
                not math.isfinite(stamp) or len(key) != 3 or
                any(not isinstance(x, str) or not x for x in key[:2]) or
                type(key[2]) is not int or key[2] < 0):
            raise ValueError("invalid event")
        payload = json.dumps([stamp, states, actions, context],
                             sort_keys=True, allow_nan=False)
        with self.db:
            self.db.execute("""INSERT INTO event(subject,session,seq,fact)
                VALUES(?,?,?,?) ON CONFLICT(subject,session,seq) DO NOTHING""",
                (*key, payload))
            eid, old = self.db.execute("""SELECT id,fact FROM event
                WHERE subject=? AND session=? AND seq=?""", key).fetchone()
            if old != payload:
                raise ValueError("same key, different raw record")
            return eid

    def explain(self, eid, revision, text):
        with self.db:
            self.db.execute("INSERT INTO note VALUES(?,?,?)", (eid,revision,text))

    def index(self, eid, encoder="delta1", encode=displacement):
        row = self.db.execute("SELECT fact FROM event WHERE id=?", (eid,)).fetchone()
        if row is None:
            raise KeyError(eid)
        z = unit(encode(json.loads(row[0])[1]))
        with self.db:
            self.db.execute("INSERT INTO embedding VALUES(?,?,?)",
                            (eid, encoder, json.dumps(z)))
        return z

    def recall(self, subject, query, k, encoder="delta1"):
        if type(k) is not int or k < 0:
            raise ValueError("invalid K")
        q = unit(query)
        scores = []
        rows = self.db.execute("""SELECT e.id,z FROM event e JOIN embedding b
            ON b.id=e.id WHERE subject=? AND encoder=?""", (subject,encoder))
        for eid, raw in rows:
            z = json.loads(raw)
            score = math.fsum(a*b for a,b in zip(q,z,strict=True))
            scores.append((eid, score))
        return sorted(scores,key=lambda x:(-x[1],x[0]))[:k]

    def regroup(self, groups, reason, old=None):
        groups = tuple(tuple(g) for g in groups)
        members = [eid for g in groups for eid in g]
        if (not reason or not groups or not all(groups) or
                len(set(members)) != len(members)):
            raise ValueError("not a partition")
        with self.db:
            rev = self.db.execute("SELECT COALESCE(MAX(created),0)+1 FROM macro").fetchone()[0]
            subjects = {self.db.execute("SELECT subject FROM event WHERE id=?",
                        (eid,)).fetchone() for eid in members}
            if None in subjects or len(subjects) != 1:
                raise ValueError("missing or mixed subject")
            if old is not None:
                if len(groups)<2 or set(self.at(old, rev-1)) != set(members):
                    raise ValueError("stale group or missing member")
                self.db.execute("UPDATE member SET until=? WHERE grp=? AND until IS NULL",
                                (rev,old))
            ids = []
            for group in groups:
                gid = self.db.execute("INSERT INTO macro(created,reason) VALUES(?,?)",
                                      (rev,reason)).lastrowid
                self.db.executemany("INSERT INTO member VALUES(?,?,?,NULL)",
                                    ((eid,gid,rev) for eid in group))
                ids.append(gid)
            return rev, tuple(ids)

    def at(self, gid, rev):
        return tuple(r[0] for r in self.db.execute("""SELECT id FROM member WHERE grp=?
            AND since<=? AND (until IS NULL OR until>?) ORDER BY id""",(gid,rev,rev)))


def positive_inputs(*vals):
    if not all(math.isfinite(x) and x >= 0 for x in vals):
        raise ValueError("nonnegative finite input required")


def evolve(mass, dt, base, importance, confidence, bonus=0., error=None, alpha=0.):
    positive_inputs(mass,dt,base,importance,confidence,bonus,alpha)
    rate = base/(1+importance)/(1+confidence)
    if alpha:
        if error is None:
            raise ValueError("missing residual")
        positive_inputs(error)
        rate += alpha*math.exp(-error)
    result = mass*math.exp(-rate*dt)+bonus
    positive_inputs(result)
    return result


def priorities(rows, floor=.1):
    positive_inputs(floor)
    if not floor:
        raise ValueError("positive floor")
    weights = []
    for mass, conf, error in rows:
        positive_inputs(mass,conf,error)
        w = mass*conf*(error+floor)
        positive_inputs(w)
        weights.append(w)
    total = math.fsum(weights)
    return tuple(x/total for x in weights) if total else ()


def sample(rows, size, seed=128):
    p = priorities(rows)
    if type(size) is not int or size < 0:
        raise ValueError("invalid batch size")
    return random.Random(seed).choices(range(len(p)),p,k=size) if p else []


def prototype(rows):
    """Weighted retrieval direction plus unweighted count, mean, population variance."""
    rows = [(unit(x),m) for x,m in rows]
    if not rows:
        raise ValueError("empty group")
    d = len(rows[0][0])
    mean, scatter, weighted = [0.]*d, [0.]*d, [0.]*d
    for n,(x,mass) in enumerate(rows,1):
        positive_inputs(mass)
        if len(x) != d:
            raise ValueError("dimension")
        for j,v in enumerate(x):
            delta = v-mean[j]
            mean[j] += delta/n
            scatter[j] += delta*(v-mean[j])
            weighted[j] += mass*v
    total = math.fsum(m for _,m in rows)
    if not total:
        raise ValueError("zero total mass")
    return n,total,unit(v/total for v in weighted),tuple(mean),math.fsum(scatter)/n


def split(rows, threshold=.2, cap=16):
    """Seed with first point and farthest neighbor. Return member IDs or defer."""
    positive_inputs(threshold)
    xs = {i:unit(v) for i,v in sorted(rows.items())}
    if len(xs)<2 or prototype((x,1) for x in xs.values())[-1]<=threshold:
        return ()
    first = next(iter(xs.values()))
    centers = first, max(xs.values(), key=lambda x:math.dist(first,x))
    prev = None
    for _ in range(cap):
        parts = [[],[]]
        for i,x in xs.items():
            parts[int(math.dist(x,centers[0])>math.dist(x,centers[1]))].append(i)
        if not all(parts):
            return ()
        if parts == prev:
            return tuple(tuple(g) for g in parts)
        centers = tuple(tuple(map(fmean,zip(*(xs[i] for i in g)))) for g in parts)
        prev = parts
    return ()


def fit(transitions):
    """Least squares for next state = current + gain * action."""
    num, den = 0., 0.
    for h,a,y in transitions:
        for v,u,w in zip(vec(h),vec(a),vec(y),strict=True):
            num += u*(w-v)
            den += u*u
    if den<=0 or not all(map(math.isfinite,(num,den,num/den))):
        raise ValueError("unidentified gain")
    return num/den


def demo():
    with closing(Journal()) as log:
        xs = {}
        transitions = []
        for i,(a,y) in enumerate([((.5,0),(1,0)),((.4,.3),(.8,.6)),
                                  ((.3,.4),(.6,.8)),((0,.5),(0,1))],1):
            eid = log.write(("A","body7",i),10*i,[(0,0),y],[a],"test")
            xs[eid] = log.index(eid)
            transitions.append(((0,0),a,y))
        print(log.recall("A",(1,0),3))
        print(prototype((z,1) for z in xs.values()))
        r,(gid,) = log.regroup([xs],"test context")
        parts = split(xs)
        rr,new = log.regroup(parts,"variance > .2",gid)
        print(r,log.at(gid,r),rr,[log.at(i,rr) for i in new])
        print("gain",fit(transitions[:2]))
        jobs = [(2,.5,.9),(1,1,.4),(1,.5,.1),(1,0,2.)]
        print(priorities(jobs),sample(jobs,8))
        print(evolve(1,2,.4,1,1,.2))


if __name__=="__main__":
    demo()
