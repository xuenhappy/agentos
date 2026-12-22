"""Slow clock simulator driven by actual trained fast-clock packets.
Capacity is in abstract units, not process RAM. An epoch is one 36-tick session.
"""
from credit import *
from collections import Counter
import math
from dataclasses import dataclass,replace

@dataclass
class Particle:
    born:int
    address:int  # opaque within-session serial; not a ground-truth object ID
    cue:torch.Tensor
    x:torch.Tensor
    state:torch.Tensor|None
    first2:torch.Tensor
    confidence:float
    mandatory:bool
    replaceable:float
    mass:float=1.
    detail:float=1.
    clock:int=0
    activation:float=0.
    awake_until:int=0
    @property
    def uid(self):return (self.born,self.address)
    @property
    def cost(self):return 1+int(self.state is not None)
    def advance(self,t,adaptive):
        dt=t-self.clock
        assert dt>=0
        self.mass*=math.exp(-.065*dt)
        self.activation*=math.exp(-.5*dt)
        eta=self.replaceable if adaptive and not self.mandatory else 0.
        self.detail*=math.exp(-(.045+.42*eta)*dt)
        self.clock=t

class River:
    def __init__(self,mode,reader,theta,limit=72,ttl=16):
        self.mode=mode
        self.reader=reader;self.theta=theta
        self.limit=limit;self.ttl=ttl
        self.live={};self.count=Counter()
    def audit(self,uid):
        # External receipt checks once. A read does not automatically refresh age.
        q=self.live.get(uid)
        if q is not None:
            q.mandatory=False
            q.activation=min(1.,q.activation+.5)
            q.mass=min(1.2,q.mass+.15)
            return True
        return False
    def step(self,t,incoming):
        for uid,q in list(self.live.items()):
            q.advance(t,self.mode in ('protected+sediment','zoned'))
            if t-q.born>=self.ttl:
                self.count['expired']+=1
                del self.live[uid]
            elif self.mode in ('protected+sediment','zoned') and not q.mandatory and q.state is not None and q.replaceable>0 and q.detail<.33:
                self.count['compacted']+=1
                q.state=None
        # incoming is transient staging, never added to persistent capacity without admission
        pool=list(self.live.values())+[replace(q) for q in incoming]
        if self.mode=='fifo':
            pool.sort(key=lambda q:q.uid,reverse=True)
        else:
            # The zoned policy reserves the three youngest cohorts after outstanding audits.
            pool.sort(key=lambda q:(q.mandatory,self.mode=='zoned' and t-q.born<3,
                                    (q.mass+.18*q.activation+.08*q.confidence)/q.cost,q.uid),reverse=True)
        new={};remaining=self.limit
        for q in pool:
            if q.cost<=remaining:
                new[q.uid]=q;remaining-=q.cost
            else:
                self.count['evicted']+=1
                if self.mode!='fifo' and q.mandatory:
                    raise BufferError("pre-reserve before accepting outstanding commitments")
        self.live=new
        self.count['peak']=max(self.count['peak'],self.limit-remaining)
        assert 0<=remaining<=self.limit
    def recover(self,session,cue,t):
        # A known session key scopes a masked cue; no access to ground-truth identities.
        pool=[q for q in self.live.values() if q.born==session]
        pred=torch.zeros(len(cue),3)
        inferred=torch.zeros(len(cue),dtype=torch.bool)
        if not pool:return pred,inferred
        kk=torch.stack([q.cue for q in pool])[None]
        score=self.reader.address(kk,torch.ones(1,len(pool),dtype=torch.bool),cue[None])[0]
        for i,r in enumerate(score.argmax(1).tolist()):
            q=pool[r]
            # A strong current match is required. An absent particle is scored as unknown.
            if (key(cue[i])[:10]@key(q.cue)[:10])<.78 or (cue[i,20:22]-q.cue[20:22]).norm()>.65:
                continue
            if t>q.awake_until:self.count['reactivated']+=1
            q.awake_until=t
            if q.state is not None:pred[i]=self.reader.readout(q.state).sign()
            else:
                pred[i,:2]=q.first2
                pred[i,2]=(q.x@self.theta).sign()
                inferred[i]=True
        return pred,inferred

def materialize(reader,packets,theta,verified):
    archive=absorb(packets)
    h=reader.fold(archive)
    out=reader.readout(h)
    a,ix,used=bindings(packets)
    rows=[];pending={}
    for t in range(len(packets)):
        items=[]
        eligible=[]
        for i in used[t].nonzero().flatten().tolist():
            seq=packets[t,ix[t]==i]
            fact=seq[seq[:,39]!=0]
            x=seq[0,COND].clone()
            confidence=0.
            if len(fact)==1 and verified:
                margin=float((x@theta)*fact[0,39])
                if margin>=1.0:confidence=1/(1+math.exp(-margin))
            commit=seq[seq[:,38]!=0]
            item=Particle(t,i,a[t,i].clone(),x,h[t,i].clone(),out[t,i,:2].sign().clone(),
                          float(seq[0,PRIO]),False,confidence,clock=t,awake_until=t)
            items.append(item)
            if len(commit)>0:eligible.append((float(commit[0,TIME]),i,item))
        if eligible:
            # an audit marker from outside the model is attached to the first observed commitment
            own=min(eligible)[2]
            own.mandatory=True
            pending[t]=own.uid
        rows.append(items)
    return rows,pending

@torch.no_grad()
def life(seed,k=10,length=64):
    p=start(seed);rd=load(Reader(),p/'reader.pt');det=load(Detector(),p/'mixed.pt')
    gate=Gate()
    gate.load_state_dict(torch.load(p/'policies.pt',map_location='cpu',weights_only=True)['joint'])
    g=gen(seed,780);gv=gen(seed,781)
    totals={};records=[];passed=0
    for j in range(k):
        w=synth(S+length,g,group=S+length)
        packets=send(detect(det,w.h))
        c,regular,ok=candidates(packets[:S])
        x=torch.cat((c[...,TAG],c[...,PRIO,None]),-1)
        d=Data(x,ok,None,None,None,None,None)
        first=gate(d).argmax(-1)
        facts=c[torch.arange(S)[:,None],PA[first]]
        theta=deposit(facts).sum(0)*3./(2*S)
        test=torch.randn(128,8,generator=gv)
        val=F.softplus(-(test@theta)*(test@w.w[0]).sign()).mean()
        verified=bool(val<.60)
        passed+=verified
        arrivals,pending=materialize(rd,packets[S:],theta,verified)
        qs=query(w.h[S:],'partial',gv)
        truths=pick(w.signs[S:],w.ids[S:,0])
        for mode in ('fifo','protected','protected+sediment','zoned'):
            r=River(mode,rd,theta)
            agg=Counter()
            for t,items in enumerate(arrivals):
                r.step(t,items)
                if t-10 in pending:
                    agg['due']+=1
                    agg['settled']+=int(r.audit(pending[t-10]))
                for delay in (2,5,8,10,16):
                    if t<delay:continue
                    source=t-delay
                    ans,inf=r.recover(source,qs[source],t)
                    ok=(ans==truths[source]).all(-1)
                    agg['queries%d'%delay]+=len(ok)
                    agg['exact%d'%delay]+=int(ok.sum())
                    full=(ans!=0).all(-1)
                    agg['direct_exact%d'%delay]+=int((ok&~inf).sum())
                    agg['inferred_exact%d'%delay]+=int((ok&inf).sum())
                    agg['inferred_wrong%d'%delay]+=int((full&inf&~ok).sum())
                    agg['direct_wrong%d'%delay]+=int((full&~inf&~ok).sum())
                    agg['absent%d'%delay]+=int((~full).sum())
                    agg['inferred_queries']+=int(inf.sum())
                    agg['inferred_exact']+=int((ok&inf).sum())
                    agg['covered%d'%delay]+=int((ans!=0).all(-1).sum())
                if j==0:
                    records.append([mode,t,len(r.live),sum(q.cost for q in r.live.values()),sum(q.mandatory for q in r.live.values()),r.count['compacted']])
                agg['occupancy']+=len(r.live)
            total=totals.setdefault(mode,Counter())
            total.update(agg)
            total.update({a:b for a,b in r.count.items() if a!='peak'})
            total['peak']=max(total['peak'],r.count['peak'])
    results={'structure_accepted':passed,'worlds':k,'epochs':length,'trace':records,'modes':{}}
    for mode,a in totals.items():
        v=dict(audit=a['settled']/a['due'],mean_particles=a['occupancy']/(k*length),
               peak=a['peak'],compacted=a['compacted'],reactivated=a['reactivated'],
               inferred=a['inferred_queries'],inferred_correct=a['inferred_exact'],due=a['due'])
        for dt in (2,5,8,10,16):
            for met in ('exact','covered'):
                v[met+str(dt)]=a[met+str(dt)]/a['queries'+str(dt)]
            bins=('direct_exact','inferred_exact','direct_wrong','inferred_wrong','absent')
            assert sum(a[met+str(dt)] for met in bins)==a['queries'+str(dt)]
            for met in bins:
                v[met+str(dt)]=a[met+str(dt)]/a['queries'+str(dt)]
        results['modes'][mode]=v
        print(seed,mode,v,flush=True)
    (p/'life.json').write_text(json.dumps(results,indent=2))

if __name__=='__main__':life(int(sys.argv[1]))
