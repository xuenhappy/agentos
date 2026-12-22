from fit_events import *
from liquid import *

def load(m,p):
    m.load_state_dict(torch.load(p,map_location="cpu",weights_only=True))
    return m.eval()

def reader_data(m,g,b=128):
    w=synth(b,g)
    q=[query(w.h,k,g) for k in ("partial","full","source","tag")]
    return absorb(send(detect(m,w.h))),torch.stack(q),observed_target(w.h)

def train(seed):
    p=start(seed)
    st=time.time();g=gen(seed,5)
    m=load(Detector(),p/'detector.pt')
    net=Reader()
    opt=torch.optim.AdamW(net.parameters(),lr=.009)
    val=reader_data(m,gen(seed,6))
    hist=[]
    pool=[reader_data(m,g) for j in range(24)]
    for step in range(401):
        bank,qs,y=pool[int(torch.randint(0,len(pool),(1,),generator=g))]
        idx=torch.randint(0,len(y),(64,),generator=g)
        i=int(torch.randint(0,4,(1,),generator=g)) if step%2 else 0
        out,att=net(bank.index(idx),qs[i,idx])
        loss=F.binary_cross_entropy(out,y[idx])
        opt.zero_grad();loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        if step%50==0:
            with torch.no_grad():
                pv=net(val[0],val[1][0])[0]
                l=F.binary_cross_entropy(pv,val[-1])
            hist.append(dict(step=step,train=float(loss.detach()),val=float(l)))
            print(seed,round(time.time()-st,1),hist[-1],flush=True)
    torch.save(net.state_dict(),p/'reader.pt')
    (p/'reader_loss.json').write_text(json.dumps(hist,indent=2))
if __name__=='__main__':train(int(sys.argv[1]))
