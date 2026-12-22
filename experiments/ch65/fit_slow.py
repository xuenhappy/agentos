"""Continuation on mixed temporal scales. No use of boundary, role or event sign labels."""
from fit_reader import *

def slow_loss(m,h):
    a,_=track(h)
    z=a[...,Z]
    # Compare old and future plateaus around the midpoint crossing.
    old=torch.stack([lag(z,i) for i in (2,3,4)]).median(0).values
    new=torch.stack([advance(z,i) for i in (1,2,3)]).median(0).values
    delta=new-old
    mid=(old+new)*.5
    u=((z-mid)*delta.sign()*22).sigmoid()
    v=((mid-lag(z))*delta.sign()*22).sigmoid()
    evidence=((delta.abs()-.58)*17).sigmoid()*u*v
    p=evidence.amax(-1)
    l,x=m(a)
    gate=F.binary_cross_entropy_with_logits(l[:,1:-1],p[:,1:-1],pos_weight=l.new_tensor(2.))
    change=(((x-delta.clamp(-1,1))**2).sum(-1)*p).sum()/p.sum().clamp_min(1)
    return gate+change

def train(seed):
    p=start(seed)
    m=load(Detector(),p/'detector.pt').train()
    opt=torch.optim.AdamW(m.parameters(),lr=.0018)
    st=time.time();g=gen(seed,8)
    val=synth(96,gen(seed,9),mode='drift')
    hist=[]
    for i in range(351):
        mode=('normal','drift','drift','noise')[i%4]
        h=synth(32,g,mode=mode).h
        loss=slow_loss(m,h)
        opt.zero_grad();loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),2.0)
        opt.step()
        if i==260:opt.param_groups[0]['lr']*=.25
        if i%50==0:
            with torch.no_grad():q=float(slow_loss(m,val.h))
            hist.append(dict(step=i,train=float(loss.detach()),val=q))
            print(seed,round(time.time()-st,1),hist[-1],flush=True)
    torch.save(m.state_dict(),p/'mixed.pt')
    (p/'mixed_loss.json').write_text(json.dumps(hist,indent=2))
if __name__=='__main__':train(int(sys.argv[1]))
