"""Never used by model training. All test streams are generated from disjoint random seeds."""
from fit_reader import *
import numpy as np

def timing(w,res,center):
    a,idx,fire,code,_=res
    true=w.ids.gather(2,idx)
    inv=true.argsort(-1)
    y=gather(code*fire[...,None],inv)
    hit=(y==w.signs[:,None])
    t=torch.arange(T)[None,:,None,None]
    offset=t-w.times[:,None]-center
    within=hit & (offset.abs()<=2)
    # Exactly one reference per trajectory and type. Use one nearest prediction.
    dist=torch.where(within,offset.abs(),100)
    best=dist.argmin(1,keepdim=True)
    off=offset.gather(1,best).squeeze(1)
    ok=within.any(1)
    strict=((offset==0)&hit).sum()
    denom=(fire.sum()+w.signs.numel())
    return dict(center_f1=float(2*strict/denom),tolerant_f1=float(2*ok.sum()/denom),
                tolerant_recall=ok.float().mean().item(),
                confirm_delay=float((off[ok].float()+center+1).mean()) if ok.any() else 0.)

def avg(lst):
    return {k:float(np.mean([d[k] for d in lst])) if k not in ['tp','pred','gold'] else sum(d[k] for d in lst) for k in lst[0]}

@torch.no_grad()
def run(seed,batches=8):
    p=start(seed)
    m=load(Detector(),p/'detector.pt')
    s=load(Detector(),p/'mixed.pt')
    reader=load(Reader(),p/'reader.pt')
    # Calibrate local increment baseline on a separate observation-only stream.
    hc=synth(256,gen(seed,14))
    count=detect(m,hc.h)[2].sum()
    lo,hi=.0,2.
    for _ in range(14):
        thr=(lo+hi)/2
        if detect(m,hc.h,'difference',thr)[2].sum()>count:lo=thr
        else:hi=thr
    result={'seed':seed,'diff_threshold':thr,'sessions_per_condition':96*batches,
            'params':{n:sum(t.numel() for t in model.parameters()) for n,model in [('event',m),('reader',reader)]}}
    for i,mode in enumerate(('normal','synchronous','noise','drift')):
        g=gen(seed,500+i);gg=gen(seed,520+i)
        records={}
        def add(k,v):records.setdefault(k,[]).append(v)
        for j in range(batches):
            w=synth(96,g,mode=mode)
            # No detector has access to w.ids, w.times or w.signs.
            cues={k:query(w.h,k,gg) for k in ('partial','source','tag','full','empty')}
            for label,model in [('fast',m),('mixed',s),('slot',m),('difference',m)]:
                res=detect(model,w.h,label,.55 if label!='difference' else thr)
                r=score_events(w,res)
                r.update(timing(w,res,int(mode=='drift')))
                add(label,r)
                if label=='slot' and mode!='normal':continue
                bank=absorb(send(res))
                add(label+'_read',retrieve_metrics(reader,bank,cues['partial'],w))
                if label=='mixed' and mode=='normal':
                    for kind in cues:
                        add('multi_'+kind,retrieve_metrics(reader,bank,cues[kind],w))
                    add('multi_last',retrieve_metrics(reader,bank,cues['partial'],w,True))
                    add('multi_wrong',retrieve_metrics(reader,bank.index(torch.arange(len(w.h)).roll(1)),cues['partial'],w))
                if label=='fast' and mode=='normal':
                    for kind in cues:
                        add('cue_'+kind,retrieve_metrics(reader,bank,cues[kind],w))
                    add('last_only',retrieve_metrics(reader,bank,cues['partial'],w,True))
                    add('wrong_bank',retrieve_metrics(reader,bank.index(torch.arange(len(w.h)).roll(1)),cues['partial'],w))
            if j==0:
                info={'times':w.times[0].tolist(),'signs':w.signs[0].tolist()}
                for k,model in [('fast',m),('mixed',s)]:
                    a,idx,e,d,l=detect(model,w.h)
                    obs=w.ids.gather(2,idx)
                    info[k]=[[int(t),int(obs[0,t,r]),int(d[0,t,r].abs().argmax()),int(d[0,t,r].sum())] for t,r in e[0].nonzero()]
                (p/('trace_'+mode+'.json')).write_text(json.dumps(info))
        result[mode]={k:avg(v) for k,v in records.items()}
        print(seed,mode,[(k,*[round(result[mode][k][v],3) for v in ('center_f1','tolerant_f1')],round(result[mode][k+'_read']['all3'],3)) for k in ('fast','mixed','difference')],flush=True)
    (p/'scores.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run(int(sys.argv[1]))
