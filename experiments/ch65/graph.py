"""Held-out graph tests: request an ambiguous relation and provide only a neighbour's landmark."""
from credit import *
from stream import PAIRS
@torch.no_grad()
def graph(seed):
    p=start(seed)
    g=gen(seed,650); gg=gen(seed,651)
    rd=load(Reader(),p/'reader.pt')
    det=load(Detector(),p/'mixed.pt')
    metrics=[]
    # For each of the three target relations ask for its successor. Only the cue
    # builder knows these test indices; no row or slot address goes to the reader.
    wanted=torch.tensor([0,1,2]);successor=torch.tensor([3,4,1])
    # use links 0->1, 0->2 and 1->0, each has an outgoing continuation
    assert (PAIRS[wanted,1]==PAIRS[successor,0]).all()
    for _ in range(8):
        w=synth(96,g)
        bank=absorb(send(detect(det,w.h)))
        inv=w.ids[:,0].argsort(-1)
        main=pick(query(w.h,'source',gg),inv[:,wanted])
        peer=pick(query(w.h,'tag',gg),inv[:,successor])
        y=w.signs[:,wanted]
        truth=inv[:,wanted]
        endpoint=key(bank.anchor)
        # Probability flows from successor to its predecessors; each row sums to <=1.
        adj=((endpoint[:,:,:10]@endpoint[:,:,10:].transpose(-1,-2))>.82)
        adj=adj&bank.used[:,None,:]&bank.used[:,:,None]
        P=adj.float()/adj.sum(2,keepdim=True).clamp_min(1)
        q=rd.address(bank.anchor,bank.used,main)
        a=rd.address(bank.anchor,bank.used,peer).softmax(-1)
        prob=rd.readout(rd.fold(bank)).sigmoid()
        ref=(endpoint@key(w.h[:,0]).transpose(1,2)).argmax(-1)
        row={}
        for label,prop in [('alone',0*a),('peer',a@P),('shuffled',a.roll(1,0)@P)]:
            score=q+(.02+.8*prop).log()
            got=score.argmax(-1)
            good=(ref.gather(1,got)==truth)&bank.used.gather(1,got)
            value=(score.softmax(-1)@prob)>.5
            row[label+'_address']=good.float().mean().item()
            row[label+'_exact']=(value==(y>0)).all(2).float().mean().item()
        metrics.append(row)
    res={k:float(np.mean([v[k] for v in metrics])) for k in metrics[0]}
    print(seed,res)
    (p/'graph.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':graph(int(sys.argv[1]))
