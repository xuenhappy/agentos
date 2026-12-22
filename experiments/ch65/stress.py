"""Negative controls. Generate new evaluation streams, leaving checkpoints frozen."""
from evaluate import *
from dataclasses import replace
@torch.no_grad()
def run_stress(seed):
    p=start(seed);m=load(Detector(),p/'mixed.pt')
    rd=load(Reader(),p/'reader.pt')
    g=gen(seed,810); trials=[]
    for i in range(8):
        w=synth(96,g)
        # Evaluation intervention: independently permute stage order for each edge.
        # Permuting the coordinates of all observations and the scoring truth consistently
        # preserves the set of event times, but makes role order uninformative.
        order=torch.rand(w.signs.shape,generator=g).argsort(-1)
        x=w.h.clone()
        o=gather(order[:,None].expand(-1,T,-1,-1),w.ids)
        x[...,Z]=x[...,Z].gather(-1,o)
        w2=replace(w,h=x,times=w.times.gather(2,order),signs=w.signs.gather(2,order))
        r=detect(m,x);b=absorb(send(r))
        scores=score_events(w2,r)
        q=retrieve_metrics(rd,b,query(x,'partial',g),w2)
        # No semantic transitions. Transient noise is preserved with same law as training.
        empty=x.clone()
        noise=torch.randn(x[...,Z].shape,generator=g)*.12
        pulse=torch.rand(noise.shape,generator=g)<.013
        empty[...,Z]=noise+pulse*.84*torch.randn(noise.shape,generator=g).sign()
        fp=detect(m,empty)[2].sum((1,2))
        empty[...,Z]=noise
        clean=detect(m,empty)[2].sum((1,2))
        # Held-out sequences with only one role activated instead of all three.
        single=x.clone();single[...,38:40]=noise[...,1:]
        predicted=detect(m,single)
        real=(torch.arange(T)[None,:,None]==w2.times[:,None,:,0]).float()*w2.signs[:,None,:,0]
        _,idx,take,dd,_=predicted
        inv=w.ids.gather(2,idx).argsort(-1)
        sent=gather(take[...,None]*dd,inv)
        tp=((real==sent[...,0])&(real!=0)).sum()
        trials.append(dict(reordered_f1=scores['f1'],reordered_all3=q['all3'],
            silent_clean=clean.float().mean().item(),silent_pulses=fp.float().mean().item(),
            silent_prob=(fp>0).float().mean().item(),single_f1=float(2*tp/(len(x)*N+take.sum())),
            absent_role_fires=sent[...,1:].abs().sum().item()/len(x)))
    ans=avg(trials)
    print(seed,ans)
    (p/'stress.json').write_text(json.dumps(ans,indent=2))
if __name__=='__main__':run_stress(int(sys.argv[1]))
