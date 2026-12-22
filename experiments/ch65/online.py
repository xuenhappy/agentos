"""One-tick streaming condenser and a bounded idempotent receiver for a single session."""
import torch
import torch.nn.functional as F
from stream import T,N,Z,track
from liquid import MAXR,TIME,SEQ,VALID

class Online:
    def __init__(self,net):
        self.net=net
        self.first=None
        self.past=[]
        self.state=None
        self.last=torch.full((N,),-99)
        self.count=0
        self.t=-1
    @torch.no_grad()
    def step(self,frame):
        if self.t+1>=T:raise RuntimeError('start a new session with a fresh namespace')
        self.t+=1
        if self.first is None:self.first=frame.clone()
        a,idx=track(torch.stack((self.first,frame))[None])
        a=a[0,1]
        t=self.t
        b=self.past[-1] if self.past else a
        c=self.past[-2] if len(self.past)>1 else self.first
        d=self.past[-3] if len(self.past)>2 else self.first
        x=torch.cat([a[:,Z]-b[:,Z],b[:,Z]-c[:,Z],b[:,Z],a[:,Z]-d[:,Z]],-1)
        u=self.net.emb(torch.cat([a,x],-1))
        v,self.state=self.net.rnn(u[:,None,:],self.state)
        pred=self.net.head(torch.cat([v[:,0,:],x],-1))
        delta=pred[:,1:]
        role=delta.abs().argmax(1)
        value=delta.gather(1,role[:,None]).sign()
        code=F.one_hot(role,3).float()*value
        i=t-1
        send=(pred[:,0].sigmoid()>.55)&(i>0)&(i-self.last>=3)
        self.last[send]=i
        self.past=(self.past+[a.clone()])[-3:]
        before=getattr(self,'indices',None)
        self.indices=idx[0,1].clone()
        if t==0:return []
        slots=send.nonzero().flatten()[:MAXR-self.count]
        self.count+=len(slots)
        header=torch.stack([torch.full_like(before,i),torch.ones_like(before),i*N+before],-1)
        return list(torch.cat([b[:,:37],code,header],-1)[slots].clone().unbind(0))

class Inbox:
    """One source namespace per instance. Expiry is tied to real time, never to read count."""
    def __init__(self,ttl=16,capacity=MAXR):
        self.ttl=ttl
        self.capacity=capacity
        self.items={}
        self.clock=0
    def advance(self,t):
        if t<self.clock:raise ValueError('arrival clock moved backwards')
        self.clock=t
        self.items={k:v for k,v in self.items.items() if t-int(v[1][TIME])<self.ttl}
    def receive(self,p,now):
        self.advance(now)
        if p.shape!=(43,) or not torch.isfinite(p).all() or p[VALID]!=1:
            return 'invalid'
        event,seq=int(p[TIME]),int(p[SEQ])
        if p[TIME]!=event or p[SEQ]!=seq or seq//N!=event or event<0 or event>now:
            return 'invalid'
        if now-event>=self.ttl:return 'expired'
        if seq in self.items:
            return 'duplicate' if torch.equal(p,self.items[seq][1]) else 'conflict'
        if len(self.items)>=self.capacity:return 'backpressure'
        self.items[seq]=(now,p.clone())
        return 'accepted'
    def view(self,known_at):
        # Rebuild retained evidence only. Causal cutoff is by receipt time, not event time.
        valid=[p for t,p in self.items.values() if t<=known_at]
        return sorted(valid,key=lambda p:(int(p[TIME]),int(p[SEQ])))
