"""Chapter 5. Purely local, single-writer reservation ledger. No external operations."""
import json
from dataclasses import dataclass, asdict
from threading import Lock


def natural(*values):
    if any(type(v) is not int or v<0 for v in values):
        raise ValueError("nonnegative integer required")


def usable(start,end,now,error,duration):
    natural(start,end,now,error,duration)
    if end<=start:
        raise ValueError("empty lease")
    return now-error>=start and now+error+duration<end


def window(stability,delay,decode):
    natural(stability,delay,decode)
    return stability-delay-decode


@dataclass(frozen=True)
class Permit:
    version:int
    start:int
    end:int
    budget:int
    threshold:int=60

    def __post_init__(self):
        natural(self.version,self.start,self.end,self.budget,self.threshold)
        if self.end<=self.start or self.threshold>100:
            raise ValueError("invalid permit")


@dataclass(frozen=True)
class Request:
    key:str
    version:int
    amount:int
    duration:int
    hard_ok:bool=True
    factors:tuple=(0,0,0,0,0)

    def __post_init__(self):
        if not isinstance(self.key,str) or not self.key or type(self.hard_ok)!=bool:
            raise ValueError("missing key or hard constraint")
        if type(self.factors)!=tuple or len(self.factors)!=5:
            raise ValueError("need five factors in percent")
        natural(self.version,self.amount,self.duration,*self.factors)
        if max(self.factors)>100:
            raise ValueError("factor out of range")


class Ledger:
    """Only a reservation. A replay of an old decision never authorizes a second use."""
    def __init__(self,permit):
        self.lock=Lock()
        self.permit=permit
        self.left=permit.budget
        self.revoked=False
        self.records={}
        self.events=[]
        self.time=-1

    def advance(self,now):
        natural(now)
        if now<self.time:
            raise ValueError("local clock regressed")
        self.time=now

    def revoke(self,now):
        with self.lock:
            self.advance(now)
            self.revoked=True
            self.events.append(dict(kind="revoke",now=now))

    def reserve(self,r,now,error):
        with self.lock:
            natural(now,error)
            self.advance(now)
            if r.key in self.records:
                old,decision=self.records[r.key]
                if old!=r:
                    raise ValueError("identifier reused with different content")
                return "receipt:"+decision
            p=self.permit
            before=self.left
            if r.version!=p.version:
                decision="wrong_version"
            elif self.revoked:
                decision="revoked"
            elif not usable(p.start,p.end,now,error,r.duration):
                decision="outside_window"
            elif r.amount>self.left:
                decision="budget"
            elif not r.hard_ok:
                decision="prohibited"
            elif sum(r.factors)>=5*p.threshold:
                decision="review"
            else:
                decision="reserved"
                self.left-=r.amount
            self.records[r.key]=(r,decision)
            self.events.append(dict(kind="request",request=asdict(r),now=now,error=error,
                                    before=before,after=self.left,decision=decision))
            return decision

    def snapshot(self):
        with self.lock:
            return json.dumps(dict(permit=asdict(self.permit),events=self.events,time=self.time))

    @classmethod
    def recover(cls,raw):
        """Rebuild and check a trusted in-process snapshot. No real-world effects to replay."""
        data=json.loads(raw)
        ledger=cls(Permit(**data["permit"]))
        for item in data["events"]:
            if item["kind"]=="revoke":
                ledger.revoke(item["now"])
            elif item["kind"]=="request":
                req=dict(item["request"])
                req["factors"]=tuple(req["factors"])
                ledger.reserve(Request(**req),item["now"],item["error"])
            else:
                raise ValueError("unknown event")
        if data["time"]!=-1:
            ledger.advance(data["time"])
        if json.loads(ledger.snapshot())!=data:
            raise ValueError("replay mismatch")
        return ledger


def run():
    ledger=Ledger(Permit(1,0,8,4))
    decisions=[]
    for r,t in [(Request("a",1,3,1),1),(Request("a",1,3,1),2),
                (Request("b",1,3,1),3),(Request("c",1,1,1,False),3),
                (Request("d",1,1,1,True,(60,)*5),3)]:
        decisions.append(ledger.reserve(r,t,1))
    ledger.revoke(4)
    restored=Ledger.recover(ledger.snapshot())
    decisions.append(restored.reserve(Request("e",1,1,1),4,1))
    return dict(legal=[t for t in range(9) if usable(0,8,t,1,1)],
                governance_ticks=(40+20+30+10)//2,year_ms=365*24*3600*1000,
                windows=[window(1000,2,1),window(3,2,10),window(60,2,10)],
                decisions=decisions,remaining=restored.left)

if __name__=="__main__":
    print(json.dumps(run(),indent=2))
