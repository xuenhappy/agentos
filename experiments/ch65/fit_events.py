import sys,time,json
from pathlib import Path
from stream import *

def start(seed):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(seed)
    p=Path("runs")/str(seed)
    p.mkdir(exist_ok=True,parents=True)
    return p

def gen(seed,tag):return torch.Generator().manual_seed(seed*10000+tag)

def train(seed):
    p=start(seed)
    st=time.time();m=Detector();g=gen(seed,0)
    opt=torch.optim.AdamW(m.parameters(),lr=.003)
    hist=[]
    monitor=synth(96,gen(seed,1))
    for i in range(501):
        loss,gate,delta=detection_loss(m,synth(32,g).h)
        opt.zero_grad();loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),2.)
        opt.step()
        if i%50==0:
            with torch.no_grad():
                probe=detection_loss(m,monitor.h)
            hist.append(dict(step=i,training=float(loss.detach()),val=float(probe[0]),
                             gate=float(probe[1]),delta=float(probe[2])))
            print(seed,round(time.time()-st,1),hist[-1],flush=True)
        if i in [350,450]: opt.param_groups[0]['lr']*=.4
    torch.save(m.state_dict(),p/'detector.pt')
    (p/'event_loss.json').write_text(json.dumps(hist,indent=2))
if __name__=='__main__':train(int(sys.argv[1]))
