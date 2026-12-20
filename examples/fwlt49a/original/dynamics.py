"""Fixed-target representation prediction. No JEPA pretraining claims."""
from toy import t,nn,F,data,tables,MASK,save
import sys
from followup import run
@t.no_grad()
def pairs(net,bank):
    x,y=data(bank)
    a,b,q,r,u=x
    o=t.full_like(y,MASK)
    d=net((a,b,q,r,u*0),o,steps=1,latent=True)
    all_d=[d.flatten(1)]
    for _ in range(4):
        d=net(x,o,prev=d,steps=1,latent=True)
        all_d.append(d.flatten(1))
    s=t.cat([F.one_hot(v,num_classes=n) for v,n in zip(x[:-1],[4,2,4,4])],1).float()
    assert t.equal(all_d[0][::2],all_d[0][1::2])
    return all_d,s,u[:,None].float()*2-1
def experiment(seed):
    net=run(seed)
    D,S,U=pairs(net,tables()[0])
    d,s,u=pairs(net,tables()[1])
    scale=D[0].square().mean().sqrt()
    D=[v/scale for v in D]; d=[v/scale for v in d]
    rows=[]
    def log(name,h,z):
        mse=(z-d[h]).square().mean()
        ratio=mse/(d[0]-d[h]).square().mean()
        rows.append(dict(seed=seed,kind=name,h=h,mse=mse.item(),relative=ratio.item()))
    for h in [1,2,4]:log('copy',h,d[0])
    for kind in ['blind','action','coverage','unroll']:
        cond=kind!='blind'
        t.manual_seed(100+seed)
        model=nn.Sequential(nn.Linear(79,128),nn.GELU(),nn.Linear(128,128),nn.GELU(),nn.Linear(128,64))
        opt=t.optim.AdamW(model.parameters(),lr=.003)
        def rollout(z,sig,a):
            return z+model(t.cat([z,sig,a if cond else a*0],1))
        for k in range(700):
            i=t.randint(len(U),(128,))
            if kind=='coverage':
                j=t.randint(4,(len(i),))
                source=t.stack([v[i] for v in D],dim=1)
                ix=t.arange(len(j))
                loss=F.mse_loss(rollout(source[ix,j],S[i],U[i]),source[ix,j+1])
            elif kind=='unroll':
                z=D[0][i]
                loss=0
                for step in range(4):
                    z=rollout(z,S[i],U[i])
                    loss=loss+.25*F.mse_loss(z,D[step+1][i])
            else:
                z=rollout(D[0][i],S[i],U[i])
                loss=F.mse_loss(z,D[1][i])
            opt.zero_grad();loss.backward();opt.step()
        with t.no_grad():
            z=d[0]
            for h in range(1,5):
                z=rollout(z,s,u)
                if h in (1,2,4):log(kind,h,z)
    low=((d[1][::2]-d[1][1::2])**2).mean()*.25
    assert rows[3]['mse']>=low.item()-1e-6
    rows.append(dict(seed=seed,kind='blind_floor',h=1,mse=low.item(),
        relative=(low/(d[0]-d[1]).square().mean()).item()))
    save('dynamics_'+str(seed)+'.csv',rows)
if __name__=='__main__':experiment(int(sys.argv[1]))
