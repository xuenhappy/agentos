"""Independent negative-control experiment for a causal gate after proposal generation."""
from evaluate import *
from stress import *

def confirm(a,code,take):
    z=a[...,Z]
    pre=torch.stack([lag(z,i) for i in (1,2,3)]).median(0).values
    # First decision at t+1. Only a weak proposal may need t+2.
    d=[((b-pre)*code).sum(-1) for b in (z,advance(z),advance(z,2))]
    early=(d[0]>.65)&(d[1]>.65)
    late=(d[1]>.48)&(d[2]>.48)&(torch.arange(z.size(1))[None,:,None]+2<z.size(1))
    return take&(early|late),take&~early&late

@torch.no_grad()
def run_confirm(seed):
    p=start(seed);m=load(Detector(),p/'mixed.pt');rd=load(Reader(),p/'reader.pt')
    out={}
    for i,mode in enumerate(('normal','drift','noise','silent')):
        rows=[]
        g=gen(seed,840+i)
        for _ in range(8):
            w=synth(96,g,mode=mode)
            if mode=='silent':
                noise=torch.randn(w.h[...,Z].shape,generator=g)*.12
                pulse=torch.rand(noise.shape,generator=g)<.013
                w.h[...,Z]=noise+pulse*.84*torch.randn(noise.shape,generator=g).sign()
            a,idx,take,code,prob=detect(m,w.h)
            yes,wait=confirm(a,code,take)
            cue=query(w.h,'partial',g)
            row={}
            for name,b in [('before',take),('after',yes)]:
                obj=(a,idx,b,code,prob)
                row[name+'_emitted']=b.float().sum().item()/len(a)
                row[name+'_any']=b.flatten(1).any(1).float().mean().item()
                if mode!='silent':
                    timing_result=timing(w,obj,int(mode=='drift'))
                    row[name+'_f1']=timing_result['center_f1']
                    row[name+'_win']=timing_result['tolerant_f1']
                    row[name+'_exact']=retrieve_metrics(rd,absorb(send(obj)),cue,w)['all3']
            row['wait_fraction']=wait.sum().item()/max(yes.sum().item(),1)
            rows.append(row)
        out[mode]=avg(rows)
        print(seed,mode,out[mode])
    (p/'confirm.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run_confirm(int(sys.argv[1]))
