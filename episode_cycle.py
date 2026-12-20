"""Chapter 129. Standard library snapshot protocol and a finite paired experiment."""
from dataclasses import dataclass
import json
import math
import random
from statistics import fmean
from episode_particles import Journal, displacement, unit, evolve, priorities, prototype


@dataclass(frozen=True)
class View:
    base: int
    cut: int
    rows: tuple  # source ID, event time, encoding


def rank(rows, q, k):
    q = unit(q)
    if type(k) is not int or k < 0:
        raise ValueError("bad k")
    pairs = [(eid,math.fsum(x*y for x,y in zip(q,z,strict=True))) for eid,t,z in rows]
    return tuple(i for i,s in sorted(pairs,key=lambda p:(-p[1],p[0]))[:k])


class Archive(Journal):
    """Single-subject append-only archive. One SQLite connection per reader/writer."""
    def __init__(self, path):
        super().__init__(path)
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=FULL;
        CREATE TABLE IF NOT EXISTS head(id INTEGER PRIMARY KEY CHECK(id=1), gen INTEGER);
        INSERT OR IGNORE INTO head VALUES(1,0);
        CREATE TABLE IF NOT EXISTS manifest(gen INTEGER PRIMARY KEY, cut INTEGER,
            n INTEGER, first REAL, last REAL);
        INSERT OR IGNORE INTO manifest VALUES(0,0,0,NULL,NULL);
        CREATE TABLE IF NOT EXISTS item(gen INTEGER REFERENCES manifest,
            eid INTEGER REFERENCES event, t REAL, z TEXT, PRIMARY KEY(gen,eid));
        """)

    def capture(self):
        self.db.execute("BEGIN")
        with self.db:
            base = self.db.execute("SELECT gen FROM head").fetchone()[0]
            raw = self.db.execute("SELECT id,subject,fact FROM event ORDER BY id").fetchall()
        if not raw or len({s for _,s,_ in raw}) != 1:
            raise ValueError("need a nonempty single-subject archive")
        rows = []
        for eid,_,fact in raw:
            t,states,_,_ = json.loads(fact)
            rows.append((eid,t,displacement(states)))
        return View(base,raw[-1][0],tuple(rows))

    def publish(self, proposal, hook=lambda phase: None):
        """Explicit crash hook for isolated child-process tests, never required to run."""
        base,cut,rows = proposal.base, proposal.cut, proposal.rows
        gen = base+1
        # Validate the captured prefix before locking. Source facts are immutable.
        raw = self.db.execute("SELECT id,subject,fact FROM event WHERE id<=? ORDER BY id",
                              (cut,)).fetchall()
        if not raw or len({s for _,s,_ in raw})!=1 or raw[-1][0]!=cut:
            raise ValueError("invalid prefix")
        expected = []
        for i,_,fact in raw:
            t,h,_,_ = json.loads(fact)
            expected.append((i,t,displacement(h)))
        times = [t for _,t,_ in expected]
        if tuple(expected)!=rows:
            raise ValueError("index and source differ")
        self.db.execute("BEGIN IMMEDIATE")
        with self.db:
            current,previous = self.db.execute("""SELECT gen,cut FROM manifest
                WHERE gen=(SELECT gen FROM head)""").fetchone()
            if current!=base or cut<=previous:
                raise ValueError("stale base or non-advancing cut")
            self.db.execute("INSERT INTO manifest VALUES (?,?,?,?,?)",
                            (gen,cut,len(rows),min(times),max(times)))
            self.db.executemany("INSERT INTO item VALUES (?,?,?,?)",
                ((gen,i,t,json.dumps(z,allow_nan=False)) for i,t,z in rows))
            hook("staged")
            actual = self.read_generation(gen)
            for q in (rows[0][2],rows[-1][2]):
                if rank(actual.rows,q,2)!=rank(expected,q,2):
                    raise ValueError("recall mismatch")
            if actual.rows!=rows:
                raise ValueError("store round trip")
            if self.db.execute("UPDATE head SET gen=? WHERE id=1 AND gen=?",
                               (gen,base)).rowcount!=1:
                raise ValueError("concurrent writer")
            hook("switched")
        hook("committed")
        return gen

    def read_generation(self, gen):
        row = self.db.execute("SELECT cut,n,first,last FROM manifest WHERE gen=?",
                              (gen,)).fetchone()
        if row is None:
            raise KeyError(gen)
        cut,n,start,end = row
        items = tuple((i,t,tuple(json.loads(z))) for i,t,z in self.db.execute(
            "SELECT eid,t,z FROM item WHERE gen=? ORDER BY eid",(gen,)))
        times = [t for _,t,_ in items]
        if ((len(items),min(times,default=None),max(times,default=None))!=(n,start,end) or
                (items[-1][0] if items else 0)!=cut):
            raise ValueError("manifest mismatch")
        return View(gen,cut,items)

    def current(self):
        # All manifests and generation rows are retained in this demonstration.
        gen = self.db.execute("SELECT gen FROM head").fetchone()[0]
        return self.read_generation(gen)


FEATURES = {"A":(1.,0.),"B":(.8,.6),"X":(0.,1.)}
TARGETS = {"A":2., "B":-1., "X":.25}
METHODS = ("direct","fifo","liquid")


@dataclass
class Entry:
    label: str
    mass: float
    count: int
    cold_ids: tuple


@dataclass(frozen=True)
class Outcome:
    online: float
    forgotten: float
    adapt: int
    retrieval: float
    size: int
    compression: float
    rare: int
    heldout: float
    steps: int
    curve: tuple


def trial(method, seed=0, cap=8, horizon=12):
    if method not in METHODS or cap<3 or horizon<6:
        raise ValueError("unsupported experiment")
    rng = random.Random(seed)
    theta, entries = [0.,0.], []
    loss, curve = [], []
    steps = 0

    def residual(label):
        return math.fsum(t*x for t,x in zip(theta,FEATURES[label]))-TARGETS[label]

    def update(label):
        nonlocal steps
        error = residual(label)
        for j,x in enumerate(FEATURES[label]):
            theta[j] -= .3*error*x
        steps += 1

    for t in range(1,2*horizon+1):
        label = "X" if t==5 else ("A" if t<=horizon else "B")
        if label!="X":
            loss.append(residual(label)**2)
        if method=="fifo":
            entries.append(Entry(label,1.,1,(t,)))
            entries = entries[-cap:]
        elif method=="liquid":
            for e in entries:
                if e.label != "X":
                    e.mass = evolve(e.mass,1,.2,1,1,error=residual(e.label)**2,alpha=.05)
            hit = next((e for e in entries if e.label==label),None)
            if hit is None:
                entries.append(Entry(label,1.,1,(t,)))
            else:
                # One replay atom per compatible context, membership archived separately.
                _,hit.mass,_,_,var = prototype([(FEATURES[label],hit.mass),
                                               (FEATURES[label],1.)])
                if var>1.e-12:
                    raise AssertionError("context mismatch")
                hit.count += 1
                hit.cold_ids += (t,)
        if label!="X":
            update(label)
            for _ in range(3):
                if method=="direct":
                    choice = label
                elif method=="fifo":
                    choice = rng.choice([e.label for e in entries if e.label!="X"])
                else:
                    p = priorities((e.mass,float(e.label!="X"),residual(e.label)**2)
                                   for e in entries)
                    choice = rng.choices(entries,p,k=1)[0].label
                update(choice)
        curve.append((residual("A")**2,residual("B")**2))

    b_errors = [r[1] for r in curve[horizon:]]
    # A three-observation confirmation, reported at its last observation.
    adapt = next((i+1 for i in range(2,horizon) if max(b_errors[i-2:i+1])<=.04),
                 horizon+1)
    matches = 0
    if entries:
        candidates = tuple((i,0,FEATURES[e.label]) for i,e in enumerate(entries))
        for label,q in FEATURES.items():
            idx, = rank(candidates,q,1)
            matches += int(entries[idx].label==label)
    return Outcome(fmean(loss),curve[-1][0]-curve[horizon-1][0],adapt,
        matches/3,len(entries),sum(e.count for e in entries)/len(entries) if entries else 0.,
        int(any(e.label=="X" for e in entries)),
        1.5**2*fmean(curve[-1]),steps,tuple(curve))


def demo():
    for m in METHODS:
        trials = [trial(m,i) for i in range(32)]
        print(m,"mean",*(round(fmean(getattr(o,k) for o in trials),6)
                  for k in ("online","forgotten","retrieval","size","compression",
                            "rare","heldout","steps")))
        print("adapt histogram",{t:sum(o.adapt==t for o in trials)
                                 for t in sorted({o.adapt for o in trials})})
        if m=="fifo":
            wide = [trial(m,i,24) for i in range(32)]
            print("fifo 24",*(round(fmean(getattr(o,k) for o in wide),6)
                for k in ("online","forgotten","retrieval","rare","heldout")))
        print("seed 0",[(i+1,round(a,5),round(b,5)) for i,(a,b) in
                         enumerate(trials[0].curve) if i+1 in (12,13,14,15,16,18,20,22,24)])


if __name__=="__main__":
    demo()
