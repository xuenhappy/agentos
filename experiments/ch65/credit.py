"""Learning a condensation policy via same-budget counterfactual alternatives.
Decisions operate on the work side. The liquid store sees only selected packets.
There is one policy decision per stream, after a bounded wait for eligible receipts.
"""
from fit_reader import *
from stream import COND,PRIO,TAG
import itertools
import numpy as np
from dataclasses import dataclass

S=12
PA=torch.tensor(list(itertools.combinations(range(N),2)))
A=len(PA)
MASK=F.one_hot(PA,N).sum(1).float()

@dataclass
class Data:
    feat:torch.Tensor   # W worlds, S sessions, N candidates, 5 observable features
    feasible:torch.Tensor # W,S,A
    stat:torch.Tensor     # W,S,A,8   retained structure statistics
    recovery:torch.Tensor # W,S,A
    future:torch.Tensor   # W,U,8    independent validation conditions
    target:torch.Tensor   # W,U
    actions:torch.Tensor  # W,S,A   transmitted count
    def subset(self,i):
        return Data(*[a[i] for a in vars(self).values()])

def candidates(p):
    # p is a work-side proposal buffer, before dispatch. At most 6 new signed receipts.
    # Separate from the channel budget. Coalesce by observed keys, NOT true identity.
    raw=p[...,39].abs()>.5
    kk=key(p)
    dupe=((kk@kk.transpose(1,2)>.8*2)&raw[:,None,:]).tril(-1).any(-1)
    c=fixed_packets(p,raw&~dupe,N)
    regular=fixed_packets(p,(~raw)&(p[...,VALID]>0),MAXR-2)
    n=c[:,:,VALID].sum(1).long()
    ok=PA[None,:,1]<n[:,None]
    ok[:,0]=True # if n<2, only the first pair, padding never transmitted
    return c,regular,ok

def deposit(p):
    # The signed fact is retained losslessly in the particle. Deduplicated candidates.
    # A derived statistic of the received feedback facts, not the latent sign schedule.
    return (p[...,: ,COND]*p[...,39,None]*p[...,VALID,None]).sum(-2)

@torch.no_grad()
def replay(det,reader,w,gg):
    p=send(detect(det,w.h))
    c,base,ok=candidates(p)
    features=torch.cat((c[...,TAG],c[...,PRIO,None]),-1)
    # A test query uses only the noisy source and two cue coordinates.
    cue=query(w.h,'partial',gg)
    tg=observed_target(w.h)[...,2]
    qwt=(3*w.h[:,0,:,PRIO]).softmax(-1)
    b=len(c)
    options=c[:,PA]
    # Replay every action in the frozen receiver from the same empty initial state.
    real=torch.cat([base[:,None].expand(-1,A,-1,-1),options],2)
    bank=absorb(real.flatten(0,1))
    probs,_=reader(bank,cue.repeat_interleave(A,0))
    q=probs[...,2].reshape(b,A,N)
    # Recovering the verified sign earns probability assigned to the correct outcome.
    quality=1-(q-tg[:,None]).abs()
    reward=(quality*qwt[:,None]).sum(-1)
    stat=deposit(options)
    count=options[...,VALID].sum(-1)
    return features,ok,stat,reward,count

def data(seed,tag,worlds,det,reader,mode='normal',u=64):
    g=gen(seed,tag);gq=gen(seed,tag+1);gv=gen(seed,tag+2)
    out=[]
    for n in range(0,worlds,6):
        k=min(worlds-n,6)
        w=synth(k*S,g,group=S,mode=mode)
        features,ok,stat,reward,count=replay(det,reader,w,gq)
        cond=torch.randn(k,u,8,generator=gv)
        val=(cond*w.w[:,None]).sum(-1).sign() # never an input to gate
        out.append([x.unflatten(0,(k,S)) for x in (features,ok,stat,reward)]+[cond,val,count.unflatten(0,(k,S))])
    return Data(*[torch.cat(s) for s in zip(*out)])

class Gate(nn.Module):
    def __init__(self):
        super().__init__()
        self.weight=nn.Parameter(torch.zeros(5))
    def forward(self,d):
        # Center source scores. Priority is standardized. Cannot access x, y, latent class or w.
        x=torch.cat((d.feat[...,:4]-.25,(d.feat[...,4:]-.5)*2),-1)
        return ((x@self.weight)@MASK.T).masked_fill(~d.feasible,-1e6)

def onehot(ix):return F.one_hot(ix,A).float()
def sample(logits,g):
    u=torch.rand(logits.shape,generator=g).clamp_min(1e-7)
    return (logits-(-u.log()).log()).argmax(-1)

def choice(stat,ix):return (stat*onehot(ix)[...,None]).sum(2)

def counterfactual(d,ix):
    # Logistic learner at theta=0, step eta=6, denominator fixed at 2*S.
    # Each alternative recomputes the structural state including all other streams.
    own=choice(d.stat,ix)
    alt=own.sum(1)[:,None,None]-own[:,:,None]+d.stat
    theta=alt*(3./(2*S))
    logits=theta.flatten(1,2)@d.future.transpose(-1,-2)
    return -F.softplus(-logits*d.target[:,None]).mean(-1).view_as(d.recovery)

def fit(d,beta,seed,shuffle=False,steps=250,init=None):
    model=Gate()
    if init is not None:model.load_state_dict(init)
    g=gen(seed,80)
    opt=torch.optim.AdamW(model.parameters(),lr=.07,weight_decay=.012)
    hist=[]
    for i in range(steps):
        z=d.subset(torch.randint(0,len(d.feat),(32,),generator=g))
        l=model(z)
        pi=l.softmax(-1)
        with torch.no_grad():
            ix=sample(l,g)
            struct=counterfactual(z,ix)
            if shuffle:
                # Shuffle only feasible alternatives within each decision.
                rand=torch.rand(struct.shape,generator=g)
                perm=(rand+(~z.feasible).float()*2).argsort(-1)
                order=(torch.arange(A)+A*(~z.feasible).long()).argsort(-1).argsort(-1)
                struct=struct.gather(-1,perm.gather(-1,order))
            u=z.recovery+beta*struct
            adv=u-(u*pi).sum(-1,keepdim=True)
        # Exact sum over the feasible pairs for this stream, sampled other streams.
        ent=-(pi*l.log_softmax(-1)).sum(-1)
        loss=-(pi*adv).sum(-1).mean()-.012*ent.mean()
        opt.zero_grad();loss.backward();opt.step()
        if i%25==0 or i==steps-1:
            hist.append(dict(step=i,weights=model.weight.detach().tolist(),entropy=ent.mean().item()))
    return model,hist

@torch.no_grad()
def evaluate(d,net,seed,beta=10):
    if net is None:ix=sample(torch.zeros_like(d.recovery).masked_fill(~d.feasible,-1e6),gen(seed,88))
    else:ix=net(d).argmax(-1)
    z=choice(d.stat,ix)
    theta=z.sum(1)*3./(2*S)
    margin=(theta[:,None]*d.future).sum(-1)*d.target
    n=(d.actions*onehot(ix)).sum(-1)
    q=(d.recovery*onehot(ix)).sum(-1).mean(1)
    l=F.softplus(-margin).mean(-1)
    f=d.feat[...,:4].argmax(-1)
    which=onehot(ix)@MASK
    valid=(d.feat[...,:4].abs().sum(-1)>0)
    stable=((f%2==0)&valid)*which
    return {'accuracy':(margin>0).float().mean(-1),'loss':l,'recovery':q,
            'old_family_share':stable.sum((1,2))/n.sum(1).clamp_min(1),
            'writes':n.mean(1),'utility':q+beta*(np.log(2.)-l)}
def train(seed,worlds=384,test=160):
    p=start(seed)
    t0=time.time()
    det=load(Detector(),p/'mixed.pt');rd=load(Reader(),p/'reader.pt')
    train=data(seed,30,worlds,det,rd)
    print(seed,'pooled train',round(time.time()-t0,1),flush=True)
    policies={'random':None}
    hist={}
    for name,beta,sh in [('recall',0.,False),('shuffled',10.,True),('joint',10.,False),('strong',40.,False)]:
        policies[name],hist[name]=fit(train,beta,seed,sh)
        print(seed,name,policies[name].weight.detach().tolist(),flush=True)
    metrics={}
    for key,tag,mode in [('heldout',100,'normal'),('reversed',110,'shift')]:
        d=data(seed,tag,test,det,rd,mode,128)
        metrics[key]={}
        if key=='reversed':
            fresh=data(seed,120,128,det,rd,'shift')
            model,hist['readapt']=fit(fresh,10.,seed,steps=180,init=policies['joint'].state_dict())
            policies['readapt']=model
        for label,gate in policies.items():
            values=evaluate(d,gate,seed)
            metrics[key][label]={k:float(v.mean()) for k,v in values.items()}
            print(seed,key,label,{k:round(float(v.mean()),4) for k,v in values.items()},flush=True)
            np.savez(p/(key+'_'+label+'.npz'),**{k:v.numpy() for k,v in values.items()})
    weights={k:v.state_dict() for k,v in policies.items() if v is not None}
    torch.save(weights,p/'policies.pt')
    (p/'policy_loss.json').write_text(json.dumps(hist,indent=2))
    (p/'credit.json').write_text(json.dumps(metrics,indent=2))
    print('seconds',time.time()-t0,flush=True)
if __name__=='__main__':train(int(sys.argv[1]))
