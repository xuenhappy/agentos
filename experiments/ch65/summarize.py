"""Summaries depend only on serialized measurements. Mean and sample SD over seeds."""
from pathlib import Path
import numpy as np
import json,csv
SEEDS=[11,23,37,53,71]
def load(seed,name):return json.loads((Path('runs')/str(seed)/(name+'.json')).read_text())
def flatten(obj,prefix=""):
    for k,v in obj.items():
        if isinstance(v,dict):yield from flatten(v,prefix+k+'.')
        elif isinstance(v,(float,int)):yield prefix+k,v

def paired(mode,name,ref,met):
    d=[]
    for s in SEEDS:
        read=lambda k:np.load(Path('runs')/str(s)/(mode+'_'+k+'.npz'))[met].astype(float)
        d.append(read(name)-read(ref))
    delta=np.stack(d)
    # Two-level descriptive bootstrap: resample trained models then paired worlds.
    g=np.random.default_rng(1566)
    samples=[]
    for _ in range(10):
        a=g.integers(0,len(SEEDS),size=(500,len(SEEDS),1))
        b=g.integers(0,delta.shape[1],size=(500,*delta.shape))
        samples.extend(delta[a,b].mean((1,2)))
    l,h=np.quantile(samples,[.025,.975])
    return dict(difference=float(delta.mean()),p025=float(l),p975=float(h),
                seed_diffs=delta.mean(1).tolist())
def summary():
    allrows=[]
    for s in SEEDS:
        row={}
        for file in ('scores','graph','life','credit','guard','stress','confirm'):
            row.update(flatten(load(s,file),file+'.'))
        allrows.append(row)
    out={}
    with open('measurements.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['metric','mean','sample_sd']+SEEDS)
        for k in allrows[0]:
            if k.endswith('.seed'):continue
            a=[r[k] for r in allrows]
            out[k]=dict(mean=float(np.mean(a)),sd=float(np.std(a,ddof=1)))
            w.writerow([k,out[k]['mean'],out[k]['sd']]+a)
    (Path('summary.json')).write_text(json.dumps(out,indent=2))
    boot={}
    for mode,k,h in [('heldout','joint','recall'),('heldout','joint','shuffled'),('heldout','guarded','recall'),('reversed','readapt','joint')]:
        for met in ['accuracy','recovery']:
            boot[mode+'.'+k+'-'+h+'.'+met]=paired(mode,k,h,met)
    Path('paired.json').write_text(json.dumps(boot,indent=2))
    for label,q in boot.items():print(label,*[round(q[a],5) for a in ['difference','p025','p975']])
    return out
if __name__=='__main__':summary()
