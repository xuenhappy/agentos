"""Independent numeric derivatives and summary; run after toy.py and dynamics.py."""
from pathlib import Path
import math,csv,statistics as st,json
import toy as T
from toy import t
import laws
def gradcheck():
    t.manual_seed(1001)
    x,y=T.data(T.tables()[0],48)
    net=T.FW("film").double()
    # toy uses float flags in its modulation layer; supply a dtype-cast prehook.
    net.film.register_forward_pre_hook(lambda module,args:(args[0].double(),))
    def loss():
        t.manual_seed(817)
        return .5*(T.ar(net,x,y)+T.mdm(net,x,y))
    loss().backward()
    errors={}
    for name,a in [('film',net.film.weight),('attention',net.qkv.weight),('draft',net.pos),('readout',net.head[1].weight)]:
        with t.no_grad():
            grad=a.grad.flatten()
            if name=='draft':
                i=7*T.W+int(grad[7*T.W:].abs().argmax())
            else: i=int(grad.abs().argmax())
            v=a.flatten();z=v[i].item()
            v[i]=z+1e-5;lp=float(loss());v[i]=z-1e-5;lm=float(loss());v[i]=z
            errors[name]=abs((lp-lm)/2e-5-grad[i].item())
    assert max(errors.values())<1e-7
    return errors
def read(prefix):
    return [r for seed in [13,37,71] for r in csv.DictReader(Path(f'{prefix}_{seed}.csv').read_text().splitlines())]
def group(prefix,by,cols):
    values=read(prefix);groups={}
    for r in values:groups.setdefault('/'.join(r[k] for k in by),[]).append(r)
    assert all(len(g)==3 for g in groups.values())
    return {k:{c:st.mean(float(r[c]) for r in v) for c in cols} for k,v in groups.items()}
def main():
    d=dict(exact=laws.run(),grad_abs=gradcheck())
    for key in ('film','token','none','fair'):
        cols=['parallel','sequential','reopen_first','reopen_second','no_recall','flip_conflict']
        if key=='fair':cols.append('exact_reverse')
        d[key]=group(key,['phase'],cols)
    d['dynamics']=group('dynamics',['kind','h'],['mse','relative'])
    d['control']=group('control',['policy'],['success','use1','utility'])
    assert d['none']['mix']['sequential']<=.6250001
    assert d['control']['direct']==d['control']['predict']
    Path("summary.json").write_text(json.dumps(d,indent=2)+'\n')
    print('Gradient checks and aggregation passed.')
if __name__=='__main__':main()
