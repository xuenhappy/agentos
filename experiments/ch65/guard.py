"""Validation-only interpolation. Never optimize the mixing coefficient on test worlds."""
from credit import *

@torch.no_grad()
def guarded(seed):
    p=start(seed)
    rd=load(Reader(),p/'reader.pt')
    det=load(Detector(),p/'mixed.pt')
    weights=torch.load(p/'policies.pt',map_location='cpu',weights_only=True)
    def mix(i):
        r=Gate()
        r.weight.copy_((1-i/20)*weights['recall']['weight']+(i/20)*weights['joint']['weight'])
        return r
    out={}
    for name,tag,mode,htag in [('normal',210,'normal',100),('reversed',220,'shift',110)]:
        validation=data(seed,tag,96,det,rd,mode,96)
        rows=[]
        for i in range(21):
            a=evaluate(validation,mix(i),seed)
            rows.append(dict(index=i,alpha=i/20,**{k:v.mean().item() for k,v in a.items()}))
        floor=rows[0]['recovery']-.02
        # One-standard-error margin for preferring a new structural selector to the default.
        base=evaluate(validation,mix(0),seed)['loss']
        best=0
        for i,row in enumerate(rows):
            drop=base-evaluate(validation,mix(i),seed)['loss']
            if row['recovery']>=floor and drop.mean()>drop.std()/len(drop)**.5 and row['loss']<rows[best]['loss']:
                best=i
        test=data(seed,htag,160,det,rd,mode,128)
        result=evaluate(test,mix(best),seed)
        only=evaluate(test,mix(0),seed)
        old='heldout' if name=='normal' else 'reversed'
        assert np.allclose(only['accuracy'].numpy(),np.load(p/(old+'_recall.npz'))['accuracy'])
        np.savez(p/(old+'_guarded.npz'),**{k:v.numpy() for k,v in result.items()})
        out[name]=dict(index=best,validation=rows,alpha=best/20,test={k:v.mean().item() for k,v in result.items()})
        print(seed,name,out[name]['alpha'],out[name]['test'],flush=True)
    (p/'guard.json').write_text(json.dumps(out,indent=2))

if __name__=='__main__':guarded(int(sys.argv[1]))
