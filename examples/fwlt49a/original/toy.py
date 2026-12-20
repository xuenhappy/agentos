"""CPU micro-experiment. Fixed finite vocab. No pre-trained models, no downloads."""
import math,itertools,random,copy,csv,sys
import torch as t
from torch import nn
from torch.nn import functional as F
t.set_num_threads(1)
t.use_deterministic_algorithms(True)
MASK=2
W=32
def tables():
    # Disjoint orbits under common xor shift; balances each row exactly.
    x=list(itertools.product(range(4),repeat=3))
    random.Random(1209).shuffle(x)
    def part(base):
        return t.tensor([[z^a for z in (0,)+row] for row in base for a in range(4)])
    return part(x[:48]),part(x[48:])
def data(p,n=None):
    if n:
        j,q,a,b,u=[t.randint(k,(n,)) for k in [len(p),4,4,2,2]]
    else:
        j,q,a,b,u=t.cartesian_prod(t.arange(len(p)),t.arange(4),t.arange(4),t.arange(2),t.arange(2)).T
    # hard read: dot product of one-hot query against four one-hot keys
    r=p[j,q]
    v=t.where(u.bool(),r,a)
    y=t.stack((v//2,(v//2)^(v%2)^b),-1)
    return (a,b,q,r,u),y
class FW(nn.Module):
    def __init__(self,mode):
        super().__init__();self.mode=mode
        self.e=nn.Embedding(6,W);self.pos=nn.Parameter(t.randn(1,9,W)*.22)
        self.norm=nn.LayerNorm(W);self.film=nn.Linear(1,2*W,bias=False)
        self.qkv=nn.Linear(W,3*W);self.out=nn.Linear(W,W)
        self.ff=nn.Sequential(nn.LayerNorm(W),nn.Linear(W,64),nn.GELU(),nn.Linear(64,W))
        self.head=nn.Sequential(nn.LayerNorm(W),nn.Linear(W,2))
    def forward(self,x,o,swap=False,drop=False,prev=None,steps=2,latent=False):
        a,b,q,r,u=x;n=len(a)
        if swap:u=1-u
        if drop:r=t.full_like(r,4)
        # Four input slots (one reserved for source token), one read, two candidates,
        # two latent drafts. Unmodified inputs are re-injected at each inner iteration.
        route=u if self.mode=="token" else t.full_like(a,5)
        ids=t.stack([a,b,q,route,r,o[:,0],o[:,1]],1)
        inp=self.e(ids)+self.pos[:,:7]
        d=self.pos[:,7:9].expand(n,2,W).clone()
        mod=(u.float()*2-1).view(n,1,1) if self.mode=="film" else t.zeros(n,1,1)
        gamma,beta=self.film(mod).chunk(2,-1)
        if prev is not None:d=prev
        for _ in range(steps):
            h=self.norm(t.cat([inp,d],1))
            h=h*(1+gamma)+beta
            Q,K,V=[v.reshape(n,9,2,16).transpose(1,2) for v in self.qkv(h).chunk(3,-1)]
            A=(Q[:,:,-2:]@K.transpose(-2,-1)/4).softmax(-1)
            d=d+self.out((A@V).transpose(1,2).reshape(n,2,W))
            d=d+self.ff(d)
        return d if latent else self.head(d)
def ar(m,x,y):
    blank=t.full_like(y,MASK)
    first=m(x,blank)[:,0]
    prefix=blank.clone();prefix[:,0]=y[:,0]
    second=m(x,prefix)[:,1]
    return (F.cross_entropy(first,y[:,0])+F.cross_entropy(second,y[:,1]))/2
def mdm(m,x,y):
    # Draw one of two noise levels uniformly. Weighted ELBO / two clean slots.
    high=t.rand(len(y),1)<.5
    mask=(t.rand_like(y.float())<.5)|high
    logits=m(x,y.masked_fill(mask,MASK))
    ce=F.cross_entropy(logits.transpose(1,2),y,reduction="none")
    return (ce*mask*(1.-.5*high.float())).sum(1).mean()
@t.no_grad()
def evaluate(m,test,seed,mode,phase):
    x,y=data(test);u=x[-1].bool()
    blank=t.full_like(y,MASK)
    def pair(swap=False,drop=False):
        z=blank.clone()
        z[:,0]=m(x,z,swap,drop)[:,0].argmax(-1)
        z[:,1]=m(x,z,swap,drop)[:,1].argmax(-1)
        return z
    def ok(z):return (z==y).all(-1).float()
    def fix(j):
        z=y.clone();z[:,j]=1-z[:,j] # insert a stale bit, then reopen the slot
        z[:,j]=MASK
        z[:,j]=m(x,z)[:,j].argmax(-1)
        return ok(z)
    pred=pair()
    record=dict(seed=seed,mode=mode,phase=phase,n=len(y),
        sequential=ok(pred).mean(),parallel=ok(m(x,blank).argmax(-1)).mean(),
        reopen_first=fix(0).mean(),reopen_second=fix(1).mean(),
        no_recall=ok(pair(drop=True))[u].mean(),flip_conflict=ok(pair(swap=True))[x[0]!=x[3]].mean())
    return {k:float(v) if t.is_tensor(v) else v for k,v in record.items()}
def train(seed,mode,steps=450):
    t.manual_seed(seed)
    train,test=tables()
    m=FW(mode)
    opt=t.optim.AdamW(m.parameters(),lr=.003)
    def run(net,opt,mix,count):
        for i in range(count):
            x,y=data(train,96)
            loss=ar(net,x,y)
            if mix:loss=.5*loss+.5*mdm(net,x,y)
            else: # consume identical RNG for same future batches
                t.rand(len(y),1);t.rand_like(y.float())
            opt.zero_grad();loss.backward()
            t.nn.utils.clip_grad_norm_(net.parameters(),1.);opt.step()
    run(m,opt,False,steps)
    yield evaluate(m,test,seed,mode,'warm')
    g=t.get_rng_state()
    for mix in [False,True]:
        if not mix and mode!='film':continue
        t.set_rng_state(g)
        model=copy.deepcopy(m)
        op=t.optim.AdamW(model.parameters(),lr=.002)
        run(model,op,mix,300)
        yield evaluate(model,test,seed,mode,'mix' if mix else 'ar')
        if mix and mode=='film':
            forecast(model,seed,train,test)

@t.no_grad()
def forecast(net,seed,train,test):
    # No true source bit in the decision features. Analytically enumerate noisy cue.
    def branches(bank):
        x,y=data(bank)
        a,b,q,r,u=x
        ok=[]
        for act in [0,1]:
            f=(a,b,q,r,t.full_like(u,act))
            z=t.full_like(y,MASK)
            for j in range(2):z[:,j]=net(f,z)[:,j].argmax(-1)
            ok.append((z==y).all(-1).double())
        outcome=t.stack(ok,1).repeat(4,1)
        hint=t.cat([u,u,u,1-u])
        same=(a==r).long().repeat(4)
        return 2*same+hint,hint,outcome
    v,_,y=branches(train)
    mean=t.stack([y[v==i].mean(0) for i in range(4)])
    v,h,y=branches(test)
    cost=t.tensor([0.,.15],dtype=t.double)
    util=y-cost
    actions={'always0':h*0,'always1':h*0+1,'hint':h,
        'predict':(mean[v]-cost).argmax(1),'direct':h*(v<2),
        'oracle':util.argmax(1)}
    rows=[]
    for k,a in actions.items():
        idx=t.arange(len(v))
        rows.append(dict(seed=seed,policy=k,n=len(v),success=y[idx,a].mean().item(),
                    use1=a.double().mean().item(),utility=util[idx,a].mean().item()))
    save('control_'+str(seed)+'.csv',rows)
def save(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
if __name__=='__main__':
    seed=int(sys.argv[1])
    print(t.__version__,seed,flush=True)
    for mode in ['film','token','none']:
        rows=list(train(seed,mode))
        print(rows[-1],flush=True);save(mode+'_'+str(seed)+'.csv',rows)
