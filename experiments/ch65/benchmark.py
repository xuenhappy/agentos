"""Single-stream CPU timing. Inputs pre-rendered. Does not time data generation."""
from online import Online
from fit_reader import *
import platform,numpy as np
@torch.inference_mode()
def bench():
    p=start(11);det=load(Detector(),p/'mixed.pt');rd=load(Reader(),p/'reader.pt')
    g=gen(11,1015)
    h=synth(144,g).h
    cue=query(h,'partial',g)
    stats=[];packets=0
    for i,frame in enumerate(h):
        e=Online(det);r=[]
        start_ns=time.perf_counter_ns
        t=start_ns()
        for row in frame:r.extend(e.step(row))
        u=start_ns()
        p=torch.zeros(1,MAXR,43)
        if r:p[0,:len(r)]=torch.stack(r)
        bank=absorb(p)
        state=rd.fold(bank)
        v=start_ns()
        a=rd.address(bank.anchor,bank.used,cue[i:i+1])
        probs=a.softmax(-1)@rd.readout(state).sigmoid()
        end=start_ns()
        if i>=16:
            stats.append([(u-t)*1e-6,(v-u)*1e-6,(end-v)*1e-6,(end-t)*1e-6])
            packets+=len(r)
    out={'python':platform.python_version(),'torch':torch.__version__,'threads':torch.get_num_threads(),
         'n':len(stats),'med_ms':np.median(stats,axis=0).tolist(),
         'p95_ms':np.percentile(stats,95,axis=0).tolist(),'mean_packet_bytes':packets*172/len(stats)}
    print(out);Path('bench.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':bench()
