"""Predefined post-pilot check: equal number of network calls; exact two-step decode."""
import toy as T
from toy import t,ar,mdm,FW
import copy,sys
@t.no_grad()
def prob(net):
    # From both masked to half survival to no mask. In paths that recover truth,
    # each first reveal has to equal y. Thus no sampling error is needed.
    x,y=T.data(T.tables()[1]);m=t.full_like(y,T.MASK)
    def prob(z):
        return net(x,z).double().softmax(-1).gather(-1,y[:,:,None]).squeeze(-1)
    p=prob(m)
    g=p.prod(-1)*.5
    for j in [0,1]:
        z=m.clone();z[:,j]=y[:,j]
        g+=.25*p[:,j]*prob(z)[:,1-j]
    return g.mean().item()
def run(seed):
    t.manual_seed(seed)
    train,test=T.tables()
    m=FW("film")
    def update(opt,net,loss):
        opt.zero_grad();loss.backward()
        t.nn.utils.clip_grad_norm_(net.parameters(),1.);opt.step()
    op=t.optim.AdamW(m.parameters(),lr=.003)
    for _ in range(450):
        x,y=T.data(train,96)
        loss=ar(m,x,y);t.rand(96,1);t.rand(96,2)
        update(op,m,loss)
    g=t.get_rng_state()
    rows=[]
    for blend in [False,True]:
        t.set_rng_state(g)
        net=copy.deepcopy(m)
        opt=t.optim.AdamW(net.parameters(),lr=.002)
        for k in range(300):
            x,y=T.data(train,96)
            if blend and k%2:
                loss=(mdm(net,x,y)+mdm(net,x,y))*.5
            else:
                loss=ar(net,x,y)
                for _ in range(2):t.rand(96,1);t.rand(96,2)
            update(opt,net,loss)
        row=T.evaluate(net,test,seed,"film","alternating" if blend else "order")
        row['exact_reverse']=prob(net)
        rows.append(row)
    T.save('fair_'+str(seed)+'.csv',rows)
    return net.eval()
    print(rows)
if __name__=='__main__':run(int(sys.argv[1]))
