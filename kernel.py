"""AgentOS: CPU reference experiments. No device access or third-party imports."""
from dataclasses import dataclass
from math import exp, expm1, isfinite, log, fsum
from collections import defaultdict
from itertools import accumulate
from statistics import mean, median

def check(*xs):
    if not all(isfinite(x) for x in xs):
        raise ValueError("non-finite input")

def decay(x,target,dt,tau):
    check(x,target,dt,tau)
    if dt<0 or tau<=0:
        raise ValueError("invalid time")
    return x + (target-x)*(-expm1(-dt/tau))

@dataclass(frozen=True)
class Job:
    name:str
    cost:tuple
    value:int
    required:bool=False

def schedule(jobs,budget):
    """Exact independent 0-1 jobs. State holds an integer mask for reconstruction."""
    jobs=tuple(jobs)
    if len({j.name for j in jobs})!=len(jobs):
        raise ValueError("job id reused")
    for v in [budget]+[j.cost for j in jobs]:
        if len(v)!=3 or any(type(x)!=int or x<0 for x in v):
            raise ValueError("need three nonnegative integer costs")
    states={(0,0,0):(0,0)}
    for t,j in enumerate(jobs):
        check(j.value)
        nxt={} if j.required else dict(states)
        for used,(score,mask) in states.items():
            key=tuple(x+y for x,y in zip(used,j.cost))
            if all(x<=cap for x,cap in zip(key,budget)):
                candidate=(score+j.value, mask | (1<<t))
                if key not in nxt or candidate[0]>nxt[key][0]:
                    nxt[key]=candidate
        states=nxt
        if not states:
            return None
    cost=min(states,key=lambda k:(-states[k][0],k))
    score,mask=states[cost]
    return score,cost,tuple(j.name for i,j in enumerate(jobs) if mask & (1<<i))

def first_half(values):
    values=tuple(values)
    check(*values)
    if not values or values[0]<=0:
        raise ValueError("positive baseline needed")
    return next((i for i,x in enumerate(values) if 2*x<=values[0]),None)

def recovery(scores,threshold,hold):
    if type(hold)!=int or hold<1: raise ValueError("hold")
    check(threshold)
    n=0
    for i,q in enumerate(scores):
        check(q)
        n=n+1 if q>=threshold else 0
        if n==hold:
            return i+1-hold,i
    return None

def credit(rows,now,reward,half_life):
    """rows are (event_id, owner, time). Duplicate observations carry no new weight."""
    check(now,reward,half_life)
    if half_life<=0: raise ValueError("half-life")
    latest={}
    for key,owner,t in rows:
        check(t)
        if t>now or latest.setdefault(key,(owner,t))!=(owner,t):
            raise ValueError("timestamp or duplicate conflict")
    if not latest: return {},reward
    origin=max(t for _,t in latest.values())
    mass=defaultdict(float)
    for owner,t in latest.values():
        mass[owner]+=exp(log(2)*((t-origin)/half_life))
    total=fsum(mass.values())
    return {k:reward*(v/total) for k,v in mass.items()},0.

@dataclass(frozen=True)
class Observation:
    group:str
    surface:str
    slip:int

def consolidate(train,test,min_groups=3,old=.5):
    """One binary outcome per independent group. Protect every represented surface."""
    train,test=list(train),list(test)
    if not 0<=old<=1 or min_groups<1: raise ValueError("configuration")
    def unique(rows):
        data={}
        for row in rows:
            if row.slip not in (0,1) or data.setdefault(row.group,row)!=row:
                raise ValueError("inconsistent group; split observations first")
        return data
    a,b=unique(train),unique(test)
    if a.keys() & b.keys(): raise ValueError("leakage")
    result={}
    for surface in sorted({r.surface for r in a.values()}):
        x=[r.slip for r in a.values() if r.surface==surface]
        y=[r.slip for r in b.values() if r.surface==surface]
        if len(x)<min_groups or not y: continue
        p=(1+sum(x))/(2+len(x))
        gain=mean((old-o)**2-(p-o)**2 for o in y)
        if gain>0: result[surface]=(p,gain)
    return result

class Workspace:
    """Finite double buffer with two output clocks. Illustrative graph loop, no trained weights."""
    def __init__(self,rows):
        self.edges=tuple(tuple(r) for r in rows)
        self.z=(0.,)*len(self.edges)
        self.armed=True
        self.k=0
        for r in self.edges:
            for j,w in r:
                check(w)
                if type(j)!=int or not 0<=j<len(self.z) or w<0: raise ValueError("bad edge")
            if fsum(w for j,w in r)>1: raise ValueError("row mass")
    def tick(self,inputs):
        if len(inputs)!=len(self.z): raise ValueError("shape")
        check(*inputs)
        if any(abs(u)>1 for u in inputs): raise ValueError("input range")
        old=self.z
        self.z=tuple(.5*old[i]+.25*fsum(w*old[j] for j,w in row)+.25*inputs[i]
                     for i,row in enumerate(self.edges))
        self.k+=1
        out=[]
        if self.armed and max(self.z,default=0)>=.4:
            out.append("probe"); self.armed=False
        elif max(self.z,default=0)<=.2:
            self.armed=True
        if self.k%4==0: out.append("report")
        return out

def control(samples,baseline,a,dt,previous,slew=.1):
    """SPC -> AHC -> TCE, same observation delivered to h and TCE."""
    check(*samples,*baseline,a,dt,previous,slew)
    if not baseline or dt<0 or min(a,previous,slew)<0 or max(a,previous)>1:
        raise ValueError("control arguments")
    if not samples:
        return None,a,previous
    center=median(baseline)
    scale=max(.05,median(abs(x-center) for x in baseline))
    s=min(1.,max(0.,(median(samples)-center)/(4*scale)))
    a=decay(a,s,dt,1 if s>a else 4)
    req=.6*s+.4*a
    return s,a,previous+max(-slew,min(slew,req-previous))

def residual(gain,delay,n=25):
    check(gain)
    if type(delay)!=int or delay<0: raise ValueError("negative delay")
    r=[1.]
    for _ in range(n):
        r.append(r[-1]-gain*r[max(0,len(r)-1-delay)])
        check(r[-1])
    return r

def experiment():
    jobs=[Job('guard',(1,1,1),2,True),Job('map',(3,4,4),8),
          Job('contact',(2,2,2),5),Job('check',(2,2,2),5)]
    w=Workspace([[(1,1.)],[(0,1.)]])
    trace=[]
    for t,u in enumerate([1]*5+[0]*7+[1]*4,1):
        events=w.tick([u,0])
        trace.append([t,u,*w.z,events])
    train=[Observation(str(i),'wet' if i<4 else 'dry',int(i<4)) for i in range(8)]
    test=[Observation('t'+o.group,o.surface,o.slip) for o in train]
    a=c=0.; ctrl=[]
    for t,x in enumerate([.2]*3+[.7]*6+[.2]*12):
        s,a,c=control([x],[.1,.2,.3],a,.5,c)
        ctrl.append([t,s,a,c])
    q=[.15,.3,.91,.65,.90,.92,.95]
    return dict(schedule=schedule(jobs,(5,5,5)),workspace=trace,
                first_half=first_half([8,7,4,6,2]), recovery=recovery(q,.9,3),
                control=ctrl,no_delay=residual(1.1,0),delayed=residual(1.1,1),
                credit=credit([('a','perception',1),('b','motor',3)],4,9,2),
                accepted=consolidate(train,test),conflict=consolidate(train,
                [Observation(o.group,o.surface,1-o.slip) for o in test]))
if __name__=='__main__':
    import json
    print(json.dumps(experiment(),ensure_ascii=False,indent=2))
