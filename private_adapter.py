"""Chapter 130. Deterministic CPU, one output, rank one, SQLite snapshots.

All examples are synthetic. Base output is x[0]. Matrix-valued PyTorch
classes are optional, imported only inside torch_classes().
"""
from dataclasses import dataclass, replace
from math import isfinite, fsum
import sqlite3


@dataclass(frozen=True)
class Adapter:
    a: tuple=(0.,1.)
    b: float=0.

    def __post_init__(self):
        if type(self.a) is not tuple or len(self.a)!=2 or not all(isfinite(v) for v in (*self.a,self.b)):
            raise ValueError("invalid weights")

    def predict(self,x,gate=1.):
        if len(x)!=2 or not all(isfinite(v) for v in x) or not 0<=gate<=1:
            raise ValueError("input or gate")
        if gate==0:
            return x[0]
        y=x[0]+gate*self.b*fsum(w*v for w,v in zip(self.a,x))
        if not isfinite(y):
            raise ValueError("non-finite prediction")
        return y

    def step(self,x,target,eta):
        if not isfinite(target) or not isfinite(eta) or eta<=0:
            raise ValueError("training example")
        err=self.predict(x)-target
        z=fsum(w*v for w,v in zip(self.a,x))
        return Adapter(tuple(w-eta*err*self.b*v for w,v in zip(self.a,x)),
                       self.b-eta*err*z)


@dataclass(frozen=True)
class Snapshot:
    owner: str
    kernel: str
    encoding: str
    generation: int
    adapter: Adapter


def connect(path,owner="patrol",kernel="base1",encoding="xy1"):
    db=sqlite3.connect(path,timeout=2.)
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS versions(
            owner TEXT, generation INTEGER, kernel TEXT, encoding TEXT,
            a1 REAL, a2 REAL, b REAL, evidence TEXT, PRIMARY KEY(owner,generation))""")
        db.execute("""CREATE TABLE IF NOT EXISTS active(
            owner TEXT PRIMARY KEY, generation INTEGER, kernel TEXT, encoding TEXT)""")
        db.execute("INSERT OR IGNORE INTO versions VALUES(?,0,?,?,0,1,0,'init')",
                   (owner,kernel,encoding))
        db.execute("INSERT OR IGNORE INTO active VALUES(?,0,?,?)",(owner,kernel,encoding))
    return db


def read(db,owner="patrol"):
    row=db.execute("""SELECT owner,kernel,encoding,generation,a1,a2,b
        FROM active JOIN versions USING(owner,generation,kernel,encoding) WHERE owner=?""",
                   (owner,)).fetchone()
    if row is None:
        raise KeyError(owner)
    return Snapshot(*row[:4],Adapter(row[4:6],row[6]))


NEW=(((2.,1.),4.),((-1.,-1.),-3.))
OLD=(((2.,0.),2.),((-2.,0.),-2.))
SHIFT=(((1.,2.),5.),((1.,-2.),-3.))


def mae(model,rows):
    if not rows:
        raise ValueError("empty validation")
    return fsum(abs(model.predict(x)-y) for x,y in rows)/len(rows)


def propose(base,steps=8):
    if type(steps) is not int or not 0<=steps<=64:
        raise ValueError("training budget")
    model=base.adapter
    for i in range(steps):
        x=(0.,(-1.)**i)
        model=model.step(x,2*x[1],.25)
    return replace(base,adapter=model)


def publish(db,snapshot,candidate,evidence,allowed,*,cancelled=False):
    if not allowed or cancelled or not evidence:
        return "blocked"
    if replace(snapshot,adapter=candidate.adapter)!=candidate:
        return "incompatible"
    new=candidate.adapter
    if (mae(new,NEW)>=mae(snapshot.adapter,NEW) or mae(new,NEW)>.01
        or mae(new,OLD)>1.e-10 or mae(new,SHIFT)>.02):
        return "rejected"
    with db:
        # Acquire the write lock before rechecking the baseline. Concurrent
        # successes advance generation, even when weights return to old values.
        db.execute("BEGIN IMMEDIATE")
        if read(db,snapshot.owner)!=snapshot:
            return "stale"
        updated=db.execute("""UPDATE active SET generation=generation+1
            WHERE owner=? AND generation=? AND kernel=? AND encoding=?""",
            (snapshot.owner,snapshot.generation,snapshot.kernel,snapshot.encoding))
        if updated.rowcount!=1:
            raise RuntimeError("generation mismatch")
        db.execute("INSERT INTO versions VALUES(?,?,?,?,?,?,?,?)",
                   (candidate.owner,candidate.generation+1,candidate.kernel,
                    candidate.encoding,*new.a,new.b,evidence))
    return "committed"


def rollback(db,snapshot,target,evidence,allowed):
    """Reissue a re-approved compatible payload under a new generation."""
    if not allowed or not evidence or type(target) is not int or not 0<=target<snapshot.generation:
        return "blocked"
    with db:
        db.execute("BEGIN IMMEDIATE")
        if read(db,snapshot.owner)!=snapshot:
            return "stale"
        row=db.execute("""SELECT a1,a2,b FROM versions
            WHERE owner=? AND generation=? AND kernel=? AND encoding=?""",
            (snapshot.owner,target,snapshot.kernel,snapshot.encoding)).fetchone()
        if row is None:
            return "incompatible"
        Adapter(row[0:2],row[2])
        next_id=snapshot.generation+1
        db.execute("INSERT INTO versions VALUES(?,?,?,?,?,?,?,?)",
                   (snapshot.owner,next_id,snapshot.kernel,snapshot.encoding,
                    *row,f"restore {target}: {evidence}"))
        db.execute("UPDATE active SET generation=? WHERE owner=?",(next_id,snapshot.owner))
    return "restored"


def torch_classes():
    import torch.nn as nn

    class IndividualAdapter(nn.Module):
        def __init__(self,d_in,d_out,rank,alpha):
            super().__init__()
            if type(rank) is not int or not 0<rank<=min(d_in,d_out) or not isfinite(alpha):
                raise ValueError("rank or scale")
            self.A=nn.Linear(d_in,rank,bias=False)
            self.B=nn.Linear(rank,d_out,bias=False)
            self.scale=alpha/rank
            nn.init.normal_(self.A.weight,std=.02)
            nn.init.zeros_(self.B.weight)

        def forward(self,x):
            return self.scale*self.B(self.A(x))

    class SharedPrivateLinear(nn.Module):
        def __init__(self,base_layer,adapter):
            super().__init__()
            self.base=base_layer.requires_grad_(False)
            self.adapter=adapter

        def forward(self,x,gate=1.):
            if not isinstance(gate,(float,int)) or not 0<=gate<=1:
                raise ValueError("scalar gate")
            shared=self.base(x)
            if not gate:
                return shared
            return shared+gate*self.adapter(x)

    return IndividualAdapter,SharedPrivateLinear


if __name__=="__main__":
    db=connect(":memory:")
    prior=read(db)
    for n in (0,1,2,3,4,6,8):
        w=propose(prior,n).adapter
        print(n,*w.a,w.b,mae(w,NEW),mae(w,OLD),mae(w,SHIFT))
    candidate=propose(prior)
    print(publish(db,prior,candidate,"train1/test1",True))
    print(publish(db,prior,candidate,"late",True))
    print(read(db))
    db.close()
