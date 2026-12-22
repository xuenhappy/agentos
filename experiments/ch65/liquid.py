"""No h or hidden truth is accepted by the liquid store. All ticks are local."""
import torch
import torch.nn.functional as F
from torch import nn
from stream import N,T,Z,key
from dataclasses import dataclass

# Transport simulation. Full-width packet = 40 float32 + three int32 (172 bytes).
# The three small integers are exactly representable in the packed float tensor.
TIME,VALID,SEQ=40,41,42
MAXR=32
CAP=8

def pick(x,i):
    return x[torch.arange(len(x))[:,None],i]

def fixed_packets(q, take, n):
    b,l,d=q.shape
    i=(torch.arange(l)[None,:]+(~take).long()*l).argsort(1)[:,:n]
    out=pick(q,i).clone()
    out[:,:,VALID]*=take.gather(1,i)
    return out*out[:,:,VALID:VALID+1]

def send(res):
    # Header SEQ uses original physical row and observation tick, not persistent track ID.
    a,idx,take,code,_=res
    t=torch.arange(a.size(1))[None,:,None].expand_as(take)
    head=torch.stack((t,take,t*N+idx),-1)
    q=torch.cat([a[...,:37],code,head],-1).flatten(1,2)
    # Limit before delivery, including false positives. New storage, detached graph.
    return fixed_packets(q,take.flatten(1),MAXR).detach().contiguous()

def bindings(p,cap=CAP,th=.80):
    # Fixed anchor allocation. Recurrent states are folded below from each slot's own stream.
    # The input is in delivery order, e.g. feedback may arrive at end of batch.
    b,m,_=p.shape
    anchor=p.new_zeros(b,cap,24)
    k=p.new_zeros(b,cap,20)
    slot=torch.zeros((b,m),dtype=torch.long)
    used=torch.zeros(b,cap,dtype=torch.bool)
    n=torch.zeros(b,dtype=torch.long)
    rows=torch.arange(b)
    keys=key(p)
    for j in range(m):
        valid=p[:,j,VALID].bool()
        sim=(k*keys[:,j,None]).sum(2)*.5
        sc,ix=sim.masked_fill(~used,-2.).max(1)
        born=valid&(sc<th)&(n<cap)
        ix=torch.where(born,n,ix)
        valid=valid&((sc>=th)|born)
        r=rows[born];c=ix[born]
        anchor[r,c]=p[r,j,:24]; k[r,c]=keys[r,j]
        used[r,c]=True
        slot[:,j]=torch.where(valid,ix,-1)
        n+=born
    return anchor,slot,used

@dataclass
class Bank:
    anchor:torch.Tensor
    used:torch.Tensor
    increments:torch.Tensor
    time:torch.Tensor
    valid:torch.Tensor
    def index(self,i):
        return Bank(*[a[i] for a in vars(self).values()])

def absorb(p,cap=CAP):
    a,s,on=bindings(p,cap)
    valid=s[:,None,:]==torch.arange(cap)[None,:,None]
    cnt=max(1,int(valid.sum(2).amax()))
    ix=(torch.arange(p.shape[1])+p.shape[1]*(~valid).long()).argsort(2)[:,:,:cnt]
    path=p[torch.arange(len(p))[:,None,None],ix]
    mask=valid.gather(2,ix)
    return Bank(a,on,path[:,:,:,Z]*mask[...,None],path[:,:,:,TIME]*mask,mask)

def query(h,kind,g):
    # Fresh masked cue. No type, sign, family, priority, source index or condition.
    cue=h[:,0,:,:24].clone()
    cue+=torch.randn(cue.shape,generator=g)*.085
    if kind=="partial":
        cue[:,:,10:20]=0
        cue[:,:,22:24]=0
    elif kind=="source":
        cue[:,:,10:]=0
    elif kind=="tag":
        cue[:,:,:20]=0
    elif kind=="empty":
        cue.zero_()
    elif kind!="full": raise ValueError(kind)
    return cue

class Reader(nn.Module):
    """Shared cell, independent recurrent states. The decoder never sees raw trajectories."""
    def __init__(self):
        super().__init__()
        self.cell=nn.GRUCell(4,20)
        self.readout=nn.Sequential(nn.Linear(20,24),nn.Tanh(),nn.Linear(24,3))
        self.log_temp=nn.Parameter(torch.tensor([2.,2.,1.]))
    def fold(self,bank,last_only=False):
        b,c,r,_=bank.increments.shape
        h=bank.increments.new_zeros(b*c,20)
        t0=bank.time.new_zeros((b,c))
        for i in range(r):
            z=bank.increments[:,:,i]
            dt=bank.time[:,:,i]-t0
            x=torch.cat([z,(dt/float(T)).unsqueeze(-1)],-1)
            prev=h if not last_only else h*0.
            a=self.cell(x.reshape(-1,4),prev)
            h=torch.where(bank.valid[:,:,i].reshape(-1,1),a,h)
            t0=torch.where(bank.valid[:,:,i],bank.time[:,:,i],t0)
        return h.reshape(b,c,-1)
    def address(self,anchor,used,cue):
        aa,qq=key(anchor),key(cue)
        logit=0.
        temp=self.log_temp.clamp(-1.,4.).exp()
        for i in range(2):
            sl=slice(i*10,i*10+10)
            logit=logit+temp[i]*(qq[...,sl]@aa[...,sl].transpose(1,2))
        delta=cue[:,:,None,20:24]-anchor[:,None,:,20:24]
        logit=logit-temp[2]*(delta.square()*(cue[:,:,None,20:24]!=0)).sum(-1)
        return logit.masked_fill(~used[:,None,:],-1e6)
    def forward(self,bank,cue,last_only=False):
        h=self.fold(bank,last_only)
        a=self.address(bank.anchor,bank.used,cue)
        probs=torch.sigmoid(self.readout(h))
        return (a.softmax(-1)@probs).clamp(1e-5,1-1e-5),a

def observed_target(h):
    # Last published semantic frame associated via endpoint observations only.
    i=(key(h[:,0])@key(h[:,-1]).transpose(1,2)).argmax(-1)
    return (pick(h[:,-1],i)[...,Z]>0).float()

def retrieve_metrics(model,bank,cue,w,last_only=False):
    probs,score=model(bank,cue,last_only)
    truth=pick(w.signs,w.ids[:,0])
    ok=(probs>=.5)==(truth>0)
    # Diagnostic nearest ground-reference address, for scoring only.
    j=score.argmax(2)
    ref=(key(bank.anchor)@key(w.h[:,0]).transpose(1,2)).argmax(2)
    right=(ref.gather(1,j)==torch.arange(N))&bank.used.gather(1,j)
    return dict(address=right.float().mean().item(),field=ok.float().mean().item(),
                all3=ok.all(-1).float().mean().item(),
                brier=((probs-(truth>0).float())**2).mean().item(),
                **{'field%d'%i:ok[...,i].float().mean().item() for i in range(3)})
