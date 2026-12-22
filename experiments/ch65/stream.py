"""Online observations and evaluation-only latent variables. CPU reference."""
from dataclasses import dataclass
import torch
from torch import nn
import torch.nn.functional as F

T,N,D=36,6,48
HINT=slice(20,24)
TAG=slice(24,28)
COND=slice(28,36)
PRIO=36
Z=slice(37,40)
PAIRS=torch.tensor([[0,1],[0,2],[1,0],[1,3],[2,3],[2,4]])

def gather(a,i): # B,T,N,F along N
    return a.gather(2,i[...,None].expand(*i.shape,a.size(-1)))

@dataclass
class World:
    h:torch.Tensor
    # Only used for independent scoring, except for w which generates downstream tasks.
    ids:torch.Tensor
    times:torch.Tensor
    signs:torch.Tensor
    family:torch.Tensor
    priority:torch.Tensor
    w:torch.Tensor

def synth(batch, g, group=1, mode="normal"):
    assert batch%group==0
    def r(*s):return torch.randn(*s,generator=g)
    def u(*s):return torch.rand(*s,generator=g)
    def ints(lo,hi,*s):return torch.randint(lo,hi,s,generator=g)
    w=F.normalize(r(batch//group,8),dim=-1)
    node=F.normalize(r(batch,5,10),dim=-1)
    # Multiple outgoing edges, including a reverse pair. No observation carries ids.
    roles=node[:,PAIRS].flatten(2)
    hint=r(batch,N,4)
    source=ints(0,4,batch,N)
    prior=u(batch,N)
    x=r(batch,N,8)
    stable=source.remainder(2)==(1 if mode=="shift" else 0)
    y=(x*w.repeat_interleave(group,0)[:,None,:]).sum(-1).sign()
    outcomes=r(batch,N,3).sign()
    outcomes[:,:,2]=torch.where(stable,y,outcomes[:,:,2])
    t0=ints(3,12,batch,N)
    if mode=="synchronous":t0=t0[:,:1].expand_as(t0)
    t1=t0+ints(4,11,batch,N)
    t2=t1+ints(4,12,batch,N)
    times=torch.stack((t0,t1,t2),-1)
    age=torch.arange(T)[None,:,None,None]-times[:,None]
    act=(age>=0).float() if mode!="drift" else ((age.float()+1)/3).clamp(0,1)
    z=act*outcomes[:,None]
    # Transient interference may also hit a real event. No clean future in h.
    spike=u(batch,T,N,3)<(.07 if mode=="noise" else .013)
    z=z+.12*r(*z.shape)+spike*r(*z.shape).sign()*.84
    keynoise=.07 if mode=="noise" else .026
    keys=roles[:,None]+keynoise*r(batch,T,N,20)
    a=hint[:,None]+.055*r(batch,T,N,4)
    src=F.one_hot(source,4)[:,None]+.035*r(batch,T,N,4)
    context=x[:,None]+.04*r(batch,T,N,8)
    pri=prior[:,None,:,None].expand(-1,T,-1,-1)
    noise=.55*r(batch,T,N,8)
    h=torch.cat([keys,a,src,context,pri,z,noise],-1)
    perm=u(batch,T,N).argsort(-1)
    return World(gather(h,perm),perm,times,outcomes,source,prior,w)

def key(h):
    return F.normalize(h[...,:20].unflatten(-1,(2,10)),dim=-1).flatten(-2)

def track(h,method="key"):
    # Causal: six persistent queries born at the first observation. Later rows may permute.
    b,t,n,_=h.shape
    if method=="slot":
        idx=torch.arange(n).view(1,1,n).expand(b,t,n)
    else:
        k=key(h)
        s=(k[:,:1]@k.transpose(-1,-2))*.5
        idx=s.argmax(-1)
        # Resolve collisions in the affected frames only. No cross-time matching to the future.
        bad=(idx.sort(-1).values.diff(dim=-1)==0).any(-1)
        if bad.any():
            ss=s[bad].clone()
            ii=torch.empty_like(idx[bad]); ar=torch.arange(len(ii))
            for _ in range(n):
                a=ss.flatten(1).argmax(1)
                l,j=a//n,a%n
                ii[ar,l]=j
                ss[ar,l,:]=-100
                ss[ar,:,j]=-100
            idx[bad]=ii
    return gather(h,idx),idx

def lag(x,n=1):
    return torch.cat((x[:,:1].expand(-1,n,-1,-1),x[:,:-n]),1)

def advance(x,n=1):
    return torch.cat((x[:,n:],x[:,-1:].expand(-1,n,-1,-1)),1)

def teaching(a):
    """Self-supervision only. Future h is never an input to Detector."""
    z=a[...,Z]
    old=torch.stack([lag(z,i) for i in (1,2,3)]).median(0).values
    new=torch.stack([advance(z,i) for i in (1,2,3)]).median(0).values
    delta=new-old
    gain=(z-lag(z))*delta
    p=((gain.amax(-1)-.34)/.42).clamp(0,1)
    return p,delta.clamp(-1,1)

class Detector(nn.Module):
    """A shared causal per-relation nucleus. At t+1 score the candidate at t."""
    def __init__(self):
        super().__init__()
        self.emb=nn.Sequential(nn.Linear(D+12,32),nn.SiLU())
        self.rnn=nn.GRU(32,32,batch_first=True)
        self.head=nn.Sequential(nn.Linear(32+12,24),nn.SiLU(),nn.Linear(24,4))
    def forward(self,h):
        z=h[...,Z]
        d=z-lag(z)
        x=torch.cat([d,lag(d),lag(z),z-lag(z,3)],-1)
        u=self.emb(torch.cat([h,x],-1))
        b,t,n,m=u.shape
        v=self.rnn(u.transpose(1,2).reshape(b*n,t,m))[0].view(b,n,t,m).transpose(1,2)
        pred=self.head(torch.cat([v,x],-1))
        # attach predictions to source time, at most one tick of confirmation latency
        pred=torch.cat([pred[:,1:],torch.zeros_like(pred[:,:1])],1)
        return pred[...,0],pred[...,1:]

def detection_loss(m,h):
    # Training uses observations alone. The latent schedule never enters this function.
    a,_=track(h)
    p,d=teaching(a)
    l,x=m(a)
    gate=F.binary_cross_entropy_with_logits(l[:,:-1],p[:,:-1],pos_weight=l.new_tensor(2.0))
    delta=(((x-d)**2).sum(-1)*p).sum()/p.sum().clamp_min(1)
    return gate+delta,gate.detach(),delta.detach()

def cooldown(p,threshold):
    b,t,n=p.shape
    last=torch.full((b,n),-99)
    keep=[]
    for k in range(t):
        fire=(p[:,k]>threshold)&(k-last>=3)&(k>0)&(k<t-1)
        last=torch.where(fire,k,last)
        keep.append(fire)
    return torch.stack(keep,1)

@torch.no_grad()
def detect(m,h,kind="network",threshold=.55):
    a,idx=track(h,"slot" if kind=="slot" else "key")
    if kind=="difference":
        d=a[...,Z]-lag(a[...,Z])
        p=d.abs().amax(-1)
    else:
        logits,d=m(a)
        p=logits.sigmoid()
    take=cooldown(p,threshold)
    role=d.abs().argmax(-1)
    value=d.gather(-1,role[...,None]).squeeze(-1).sign()
    code=F.one_hot(role,3).float()*value[...,None]
    return a,idx,take,code,p

@torch.no_grad()
def score_events(w,res):
    a,idx,take,code,p=res
    true=w.ids.gather(2,idx)
    # Return to real object order for evaluation only. One row per directed link.
    inv=true.argsort(-1)
    y=gather(code*take[...,None],inv)
    gold=(torch.arange(T)[None,:,None,None]==w.times[:,None])*w.signs[:,None]
    yes=(y==gold)&(gold!=0)
    hit=yes.sum().item(); n=take.sum().item(); ng=(gold!=0).sum().item()
    overlap=((gold!=0).sum((2,3))>=2)[:,:,None,None]
    def f(n1,n2):return float(n1)/max(1,float(n2))
    v=dict(precision=f(hit,n),recall=f(hit,ng),f1=f(2*hit,n+ng),
           overlap=f((yes&overlap).sum(),((gold!=0)&overlap).sum()),
           track=(true==true[:,:1]).float().mean().item(),
           emitted=f(n,len(a)),tp=hit,pred=n,gold=ng)
    for k in range(3):
        g=(gold[...,k]!=0)
        v["stage%d"%k]=f(yes[...,k].sum(),g.sum())
    return v
