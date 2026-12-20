"""Appendix H. Standalone CPU-only scalar masked attention loop and replay lab.

No learned model, sensors, network, device I/O, or external side effects.
Each value has a role and a mask. Outputs are a textual classification and
a numeric image of input inconsistency, never commands. Python 3.10+.
"""
import argparse
from dataclasses import asdict,dataclass
from math import exp,fsum,isfinite
import json

MODES=("full","fixed","fast","no_ahc","cold","trust_age")
ROLES=("a","b","self","urgent","direction","pressure","text","image")
MASKS=((0,1,4,6),(2,3,5,7),(4,6),(2,5,7))


def natural(x):
    return type(x) is int and x>=0


@dataclass(frozen=True)
class Sample:
    tick:int
    a:int
    b:int
    urgent:bool=False


@dataclass(frozen=True)
class State:
    tick:int=-1
    cells:tuple=(0.,0.,0.,0.)
    affect:float=0.


@dataclass(frozen=True)
class Request:
    name:str
    begin:int
    end:int


@dataclass(frozen=True)
class Event:
    key:str
    tick:int
    payload:tuple


@dataclass(frozen=True)
class Step:
    tick:int
    sample:Sample
    fresh:bool
    conflict:bool
    urgent:bool
    discrepancy:float
    affect:float
    gain:float
    held:bool
    cells:tuple
    text:str
    image:tuple
    receipts:tuple


def attention(x,mask,q):
    """Single head, key/query/value width 1, identity projections."""
    dots=[q*x[j] for j in mask]
    peak=max(dots)
    w=[exp(v-peak) for v in dots]
    return fsum(a*x[j] for a,j in zip(w,mask))/fsum(w)


def valid_cells(cells):
    return (len(cells)==4 and all(isfinite(v) and -1<=v<=1 for v in cells)
            and min(cells[1],cells[3])>=0)


def transform(inputs,old,gain):
    if (len(inputs)!=4 or not valid_cells(old) or not 0<=gain<=1
            or not all(isfinite(v) and -1<=v<=1 for v in inputs)
            or min(inputs[2],inputs[3])<0):
        raise ValueError("workspace or gain")
    x=tuple(inputs)+tuple(old)
    out=[]
    for i,mask in enumerate(MASKS):
        q=old[i]
        value=attention(x,mask,q)
        v=(1-gain)*q+gain*value
        out.append(min(1.,max(-1.,v)))
    return tuple(out)


def observe(k,s,trust_age=False):
    if not natural(k) or not natural(s.tick) or s.tick>k or type(s.urgent) is not bool:
        raise ValueError("clock or urgent")
    if any(type(v) is not int or v not in (-1,0,1) for v in (s.a,s.b)):
        raise ValueError("report")
    fresh=k==s.tick
    a,b=(s.a,s.b) if fresh or trust_age else (0,0)
    conflict=not a or not b or a!=b
    return fresh, (a,b,float(conflict),float(s.urgent))


def advance(prev,k,sample,mode="full"):
    if (mode not in MODES or type(prev.tick) is not int or prev.tick+1!=k
            or not 0<=prev.affect<=1 or not valid_cells(prev.cells)):
        raise ValueError("mode, version or affect")
    fresh,I=observe(k,sample,mode=="trust_age")
    a,b,c,u=I
    # self discrepancy c reaches I, AHC and TCE. Emergency u reaches I and TCE.
    affect=0. if mode=="no_ahc" else .5*(prev.affect+c)
    held=bool(c or u or affect>.2)
    gain=.45 if mode=="fixed" else (.95 if c or u or affect>.05 else .45)
    old=(0.,)*4 if mode=="cold" else prev.cells
    if mode=="fast":
        gain=.95
    # SPC also reports normalized internal disagreement to the input workspace.
    disagreement=abs(old[0]-old[2])/2
    surface=max(c,disagreement)
    cells=transform((a,b,surface,u),old,gain)
    state=State(k,cells,affect)
    return state,fresh,I,held,gain,disagreement


class Mailbox:
    """Persistent only across simulated compute restarts in this process."""
    def __init__(self):
        self.entries={}

    def put(self,event):
        old=self.entries.get(event.key)
        if old is not None:
            if old.payload!=event.payload:
                raise ValueError("conflicting payload")
            return "duplicate"
        self.entries[event.key]=event
        return "accepted"


REQUESTS=(Request("A",0,8),Request("B",8,19),Request("C",20,31))
PICTURES=(Request("X",8,11),Request("Y",20,22))


def gate(k,state,current,held,mailbox,requests=REQUESTS,pictures=PICTURES):
    if state.tick!=k or not valid_cells(state.cells):
        raise ValueError("wrong candidate version")
    a,b,c,u=current
    d,p,o,m=state.cells
    text="open" if o>=.45 else ("closed" if o<=-.45 else "")
    image=(0.,m,0.,0.)
    receipts=[]
    for r in requests:
        if r.begin<=k<r.end and text and not held and a==b!=0 and (o*a>0) and not u and not c:
            key="text/"+r.name
            if key not in mailbox.entries:
                receipts.append((key,mailbox.put(Event(key,k,(text,)))))
    for r in pictures:
        if r.begin<=k<r.end and c and m>=.2:
            key="image/"+r.name
            if key not in mailbox.entries:
                receipts.append((key,mailbox.put(Event(key,k,image))))
    return text,image,tuple(receipts)


def tick(prev,k,s,mode,box):
    state,fresh,I,held,gain,disagreement=advance(prev,k,s,mode)
    text,image,receipts=gate(k,state,I,held,box)
    return state,Step(k,s, fresh,bool(I[2]),s.urgent,disagreement,state.affect,gain,held,state.cells,
                      text,image,receipts)


def stimulus(k):
    if not natural(k):
        raise ValueError("tick")
    if k<8:
        return Sample(k,1,1)
    if k<10:
        return Sample(k,1,-1,k==8)
    if k==10:
        return Sample(k,0,-1)
    if k<20:
        return Sample(k,-1,-1)
    if k<22:
        return Sample(19,-1,-1)
    return Sample(k,1,1)


def truth(k):
    """Evaluator only. Never an input to cognition or gating."""
    return "closed" if 8<=k<20 else "open"


def run(mode="full",restart=False,n=32,fault_width=0):
    if mode not in MODES or not natural(n) or n<32 or n>50000:
        raise ValueError("experiment")
    if not natural(fault_width) or fault_width>8:
        raise ValueError("fault width")
    state=State()
    box=Mailbox()
    journal={}
    rows=[]
    checkpoint=None
    for k in range(n):
        if k==10 and restart:
            state=checkpoint
            # Replay already observed frames; consult the independent mailbox.
            for old in range(6,10):
                state,replayed=tick(state,old,journal[old],mode,box)
                if replayed.receipts or state.cells!=rows[old].cells or state.affect!=rows[old].affect:
                    raise AssertionError("replay diverged")
        sample=Sample(k,-1,-1) if k<fault_width else stimulus(k)
        if 6<=k<10:
            journal[k]=sample
        state,row=tick(state,k,sample,mode,box)
        rows.append(row)
        if k==5:
            checkpoint=state
    return tuple(rows),tuple(box.entries.values())


def evaluate(rows,events):
    by_key={x.key:x for x in events}
    summary={}
    for req in REQUESTS:
        e=by_key.get("text/"+req.name)
        if e is None:
            summary[req.name]="miss"
        else:
            verdict=e.payload==(truth(e.tick),)
            summary[req.name]=[e.tick,e.payload[0],"correct" if verdict else "wrong"]
    summary["images"]=[e.tick for e in events if e.key.startswith("image/")]
    summary["first_stable"]=[]
    for start,stop in ((11,20),(22,32)):
        first=next((k for k in range(start,min(stop,len(rows))-2)
                    if all(r.text==truth(r.tick) and not r.held for r in rows[k:k+3])),None)
        summary["first_stable"].append(first)
    summary["silent"]=len(rows)-len(set(e.tick for e in events))
    return summary


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--mode",choices=MODES)
    parser.add_argument("--restart",action="store_true")
    parser.add_argument("--trace",action="store_true")
    parser.add_argument("--fault-width",type=int,choices=range(9),default=0)
    args=parser.parse_args()
    for mode in (args.mode,) if args.mode else MODES:
        rows,events=run(mode,args.restart,fault_width=args.fault_width)
        r={"mode":mode,"fault_width":args.fault_width,"summary":evaluate(rows,events)}
        if args.trace:
            r.update(rows=[asdict(x) for x in rows],events=[asdict(x) for x in events])
        print(json.dumps(r,allow_nan=False))


if __name__=="__main__":
    main()
