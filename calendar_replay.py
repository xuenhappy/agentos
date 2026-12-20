"""Appendix P. Ninety logical days, no device access or nonstandard imports."""
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import date, timedelta
from heapq import nlargest
import json
import math
from pathlib import Path
from statistics import fmean
import subprocess
import sys
import tempfile

from episode_particles import Journal, evolve
from kernel import Observation, consolidate


START = date(2025,1,1)
SURFACES = ("wet","dry")


def calendar(day):
    if type(day) is not int or not 1<=day<=90:
        raise ValueError("logical day")
    return (START + timedelta(days=day-1)).isoformat()


def source(day):
    """One source session per day. Record 9 is later disqualified by calibration."""
    calendar(day)
    return ("wet" if day%2 else "dry"), int(day%2==1 and day!=9)


@dataclass(frozen=True)
class Evidence:
    eid: int
    day: int
    surface: str
    slip: int

    @property
    def role(self):
        return "test" if self.day%7==0 else "train"


@dataclass(frozen=True)
class Proposal:
    base: int
    cut: int
    day: int
    rows: tuple
    values: tuple


def estimate(rows):
    stats = Counter()
    for e in rows:
        if e.role=="train":
            stats[e.surface,"n"] += 1
            stats[e.surface,"s"] += e.slip
    return tuple((1+stats[k,"s"])/(2+stats[k,"n"]) for k in SURFACES)


def loss(rows,values,role="test"):
    return tuple(fmean((values[j]-r.slip)**2 for r in rows
                       if r.surface==k and r.role==role)
                 for j,k in enumerate(SURFACES))


def parent_gate(rows):
    train,valid = [],[]
    for r in rows:
        dest = train if r.role=="train" else valid
        dest.append(Observation(str(r.day),r.surface,r.slip))
    return consolidate(train,valid,min_groups=3,old=.5)


class Ledger(Journal):
    """One writer. Raw facts are durable before admission. All later edits append."""
    def __init__(self,path):
        super().__init__(path)
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=FULL;
        CREATE TABLE IF NOT EXISTS edit (
          seq INTEGER PRIMARY KEY, day INTEGER, eid INTEGER REFERENCES event,
          kind TEXT CHECK(kind IN ('admit','revoke')), reason TEXT, UNIQUE(eid,kind));
        CREATE TABLE IF NOT EXISTS model (
          v INTEGER PRIMARY KEY, day INTEGER, cut INTEGER, wet REAL, dry REAL, why TEXT);
        INSERT OR IGNORE INTO model VALUES(0,0,0,.5,.5,'prior');
        CREATE TABLE IF NOT EXISTS active (
          singleton INTEGER PRIMARY KEY CHECK(singleton=1), v INTEGER REFERENCES model);
        INSERT OR IGNORE INTO active VALUES(1,0);
        CREATE TABLE IF NOT EXISTS support (
          v INTEGER REFERENCES model, eid INTEGER REFERENCES event, role TEXT,
          PRIMARY KEY(v,eid));
        CREATE TABLE IF NOT EXISTS review (
          day INTEGER, base INTEGER, cut INTEGER, status TEXT, wet REAL, dry REAL);
        """)

    def head(self):
        return self.db.execute("""SELECT v,day,cut,wet,dry,why FROM model
                    WHERE v=(SELECT v FROM active)""").fetchone()

    def cut(self):
        return self.db.execute("SELECT COALESCE(max(seq),0) FROM edit").fetchone()[0]

    def now(self):
        return max(self.head()[1],self.db.execute(
            "SELECT COALESCE(max(day),0) FROM edit").fetchone()[0],
            self.db.execute("SELECT COALESCE(max(day),0) FROM review").fetchone()[0])

    def ingest(self,day,*,stop_after_fact=False):
        surface,slip = source(day)
        if day<self.now() and not self.db.execute(
                "SELECT id FROM event WHERE subject='A' AND session=?",
                (calendar(day),)).fetchone():
            raise ValueError("late day")
        eid = self.write(("A",calendar(day),1),day,[(0.,),(float(slip),)],
                         [(1.,)],{"surface":surface})
        if stop_after_fact:
            raise RuntimeError("interrupted before admission")
        self.admit(eid,day)
        return eid

    def admit(self,eid,day):
        calendar(day)
        self.db.execute("BEGIN IMMEDIATE")
        with self.db:
            if self.db.execute("SELECT 1 FROM edit WHERE eid=? AND kind='admit'",
                               (eid,)).fetchone():
                return False
            row = self.db.execute("SELECT subject,fact FROM event WHERE id=?",(eid,)).fetchone()
            if (not row or row[0]!="A" or day < self.now() or
                    json.loads(row[1])[0] > day):
                raise ValueError("invalid admission")
            self.db.execute("INSERT INTO edit(day,eid,kind,reason) VALUES(?,?,'admit','checked')",
                            (day,eid))
        return True

    def rows(self,cut):
        if type(cut) is not int or not 0<=cut<=self.cut():
            raise ValueError("cut")
        for eid,fact in self.db.execute("""SELECT a.eid,e.fact FROM edit a
                JOIN event e ON e.id=a.eid WHERE a.kind='admit' AND a.seq<=?
                AND NOT EXISTS(SELECT 1 FROM edit r WHERE r.kind='revoke'
                AND r.eid=a.eid AND r.seq<=?) ORDER BY a.seq""",(cut,cut)):
            day,h,_,context=json.loads(fact)
            yield Evidence(eid,day,context["surface"],int(h[-1][0]))

    def recall(self,surface,day,slots=4,*,cut=None):
        """A historical query is for audit only. It never writes active state."""
        calendar(day)
        if surface not in SURFACES or type(slots) is not int or not 1<=slots<=4:
            raise ValueError("scope or capacity")
        if cut is None:
            cut = self.cut()
        if type(cut) is not int or self.db.execute(
              "SELECT 1 FROM edit WHERE seq<=? AND day>? LIMIT 1",(cut,day)).fetchone():
            raise ValueError("future cut")
        stream = ((evolve(1,day-e.day,math.log(2)/30,0,0),e.eid)
                  for e in self.rows(cut) if e.surface==surface)
        return nlargest(slots,stream)

    def propose(self,day,distort=False):
        calendar(day)
        self.db.execute("BEGIN")
        with self.db:
            if day<self.now():
                raise ValueError("clock reversal")
            base,cut = self.head()[0],self.cut()
            data = tuple(self.rows(cut))
        if distort:
            data = tuple(Evidence(e.eid,e.day,e.surface,0)
                         if e.role=="train" and e.surface=="wet" else e for e in data)
        return Proposal(base,cut,day,data,estimate(data))

    def _install(self,day,values,why,rows):
        """Only called under the writer transaction after a successful check."""
        v=self.head()[0]+1
        self.db.execute("INSERT INTO model VALUES(?,?,?,?,?,?)",(v,day,self.cut(),*values,why))
        self.db.executemany("INSERT INTO support VALUES(?,?,?)",((v,e.eid,e.role) for e in rows))
        self.db.execute("UPDATE active SET v=? WHERE singleton=1",(v,))
        return v

    def revoke(self,eid,day,reason,*,hook=lambda:None):
        calendar(day)
        if not reason:
            raise ValueError("missing revocation reason")
        self.db.execute("BEGIN IMMEDIATE")
        with self.db:
            prior=self.db.execute("SELECT reason FROM edit WHERE kind='revoke' AND eid=?",
                                  (eid,)).fetchone()
            if prior:
                if prior!=(reason,):
                    raise ValueError("inconsistent retry")
                return False
            if day<self.now() or not self.db.execute(
                "SELECT 1 FROM edit WHERE eid=? AND kind='admit'",(eid,)).fetchone():
                raise ValueError("not an active event")
            self.db.execute("INSERT INTO edit(day,eid,kind,reason) VALUES(?,?,'revoke',?)",
                            (day,eid,reason))
            if self.db.execute("SELECT 1 FROM support WHERE v=? AND eid=?",
                               (self.head()[0],eid)).fetchone():
                self._install(day,(.5,.5),"fallback",())
            hook()
        return True

    def publish(self,p,*,hook=lambda:None):
        calendar(p.day)
        self.db.execute("BEGIN IMMEDIATE")
        with self.db:
            head = self.head()
            if (p.base,p.cut)!=(head[0],self.cut()) or p.day<self.now():
                return "stale"
            raw = tuple(self.rows(p.cut))
            ref = parent_gate(raw)
            if (len(p.values)!=2 or any(not math.isfinite(x) or not 0<=x<=1 for x in p.values)):
                raise ValueError("invalid probability")
            if set(ref)!=set(SURFACES):
                verdict = "insufficient"
            else:
                findings = []
                if raw!=p.rows or estimate(raw)!=p.values:
                    findings.append("lineage")
                before,after=loss(raw,head[3:5]),loss(raw,p.values)
                if any(a>b+1.e-12 for a,b in zip(after,before)) or not any(
                        a<b-1.e-12 for a,b in zip(after,before)):
                    findings.append("risk")
                verdict = "+".join(findings) or "accepted"
            self.db.execute("INSERT INTO review VALUES(?,?,?,?,?,?)",
                            (p.day,p.base,p.cut,verdict,*p.values))
            if verdict=="accepted":
                self._install(p.day,p.values,"verified",raw)
                hook()
            return verdict


def crash(path):
    """Abort one child in an isolated database after model switch, before commit."""
    child = ("import os,sys; from calendar_replay import Ledger; "
             "l=Ledger(sys.argv[1]); l.publish(l.propose(38),hook=lambda:os._exit(73))")
    r=subprocess.run([sys.executable,"-c",child,str(Path(path).resolve())],
                     cwd=Path(__file__).resolve().parent,timeout=30)
    if r.returncode!=73:
        raise RuntimeError("child did not reach intended interruption")


def replay(path,interrupt=True):
    """Use an empty dedicated file. All day numbers are logical dates."""
    out = {"prequential":[], "snapshots":[], "events":[]}
    log=Ledger(path)
    try:
        if log.db.execute("SELECT 1 FROM event").fetchone():
            raise ValueError("nonempty trial")
        for day in range(1,91):
            head = log.head()
            surface,slip=source(day)
            out["prequential"].append((day,head[0],(head[3+SURFACES.index(surface)]-slip)**2))
            eid = log.ingest(day)
            if day==9:
                disputed=eid
            if day==38 and interrupt:
                old=log.head()
                log.close()
                crash(path)
                log=Ledger(path)
                if old!=log.head() or log.cut()!=38:
                    raise RuntimeError("partial commit")
                out["events"].append([day,"crash",old[0],log.head()[0],log.cut()])
            if day==45:
                pending=log.propose(day)
                log.revoke(disputed,day,"calibration withdrawn")
                fallback=log.head()
                out["events"].append([day,"revoked",disputed,fallback[0],log.publish(pending)])
            if day==70:
                p=log.propose(day,True)
                raw=tuple(log.rows(p.cut))
                out["distortion"]={"candidate":p.values,"training":loss(p.rows,p.values,"train"),
                    "original_training":loss(raw,p.values,"train"),"test":loss(raw,p.values),
                    "before":loss(raw,head[3:5]),"decision":log.publish(p)}
            if day in (31,45,59,90):
                p=log.propose(day)
                outcome=log.publish(p)
                if outcome!="accepted":
                    raise RuntimeError(outcome)
                out["snapshots"].append([day,len(p.rows),log.head(),loss(p.rows,p.values),
                    log.recall("wet",day)])
        out["versions"]=list(log.db.execute("SELECT * FROM model ORDER BY v"))
        out["counts"]=[log.db.execute("SELECT count(*) FROM "+table).fetchone()[0]
                       for table in ("event","edit","model","support","review")]
        out["integrity"]=log.db.execute("PRAGMA integrity_check").fetchone()[0]
        out["blocks"]=[(a,b,fmean(x for day,v,x in out["prequential"] if a<=day<=b))
                        for a,b in [(1,31),(32,45),(46,59),(60,90)]]
    finally:
        log.close()
    return out


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as folder:
        result = replay(Path(folder)/"replay.db")
        result.pop("prequential")
        print(json.dumps(result,ensure_ascii=False))
