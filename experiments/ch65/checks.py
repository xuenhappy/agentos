"""Executable component-level regression tests. Run after fitting or use saved weights."""
import unittest
from credit import *
from online import Online,Inbox
from river import River,Particle

def test_models():
    p=start(11)
    return load(Detector(),p/'mixed.pt'),load(Reader(),p/'reader.pt')

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.det,cls.rd=test_models()
        cls.w=synth(24,gen(11,890),group=S)
        cls.buf=send(detect(cls.det,cls.w.h))
    def test_online_equals_batch(self):
        for h,p in zip(self.w.h,self.buf):
            engine=Online(self.det)
            seq=[]
            for t,frame in enumerate(h):
                drops=engine.step(frame)
                for z in drops:self.assertEqual(z[TIME].item(),t-1)
                seq.extend(drops)
            torch.testing.assert_close(torch.stack(seq),p[p[:,VALID]>0])
    def test_no_lookahead(self):
        after=self.w.h.clone()
        after[:,18:]=0
        ra=detect(self.det,self.w.h)
        rb=detect(self.det,after)
        for a,b in zip(ra,rb):torch.testing.assert_close(a[:,:17],b[:,:17])
    def test_equivariance(self):
        z=self.w.h.flip(2)
        a=self.buf
        b=send(detect(self.det,z))
        # Reorder within the delivered set. Time and roles, not storage slot IDs, are compared.
        for x,y in zip(a,b):
            ordered=lambda t:t[t[:,0].argsort(),:SEQ]
            torch.testing.assert_close(ordered(x),ordered(y))
    def test_no_state_aliasing(self):
        h=self.w.h.clone()
        p=send(detect(self.det,h))
        h.zero_()
        torch.testing.assert_close(p,self.buf)
        bank=absorb(p);z=bank.anchor.clone();p.zero_()
        torch.testing.assert_close(bank.anchor,z)
    def test_no_rain(self):
        p=torch.zeros_like(self.buf)
        bank=absorb(p)
        self.assertEqual(bank.used.sum().item(),0)
        self.assertFalse(bank.valid.any().item())
    def test_dedup(self):
        p=self.buf[0,0].clone()
        t=int(p[TIME])+2
        box=Inbox(7)
        self.assertEqual(box.receive(p,t),'accepted')
        self.assertEqual(box.receive(p,t+1),'duplicate')
        pp=p.clone();pp[Z]*=-1
        self.assertEqual(box.receive(pp,t+1),'conflict')
        self.assertEqual(len(box.view(t-1)),0)
        self.assertEqual(len(box.view(t)),1)
        self.assertEqual(box.receive(p,t+5),'expired')
        self.assertFalse(box.items)
    def test_malformed_header(self):
        box=Inbox(50)
        for k,x in [(TIME,float('nan')),(SEQ,float('inf')),(SEQ,1.5),(TIME,3.1)]:
            p=self.buf[0,0].clone()
            p[k]=x
            self.assertEqual(box.receive(p,T),'invalid')
        self.assertFalse(box.items)
    def test_unverified_never_substituted(self):
        q=Particle(0,1,torch.zeros(24),torch.zeros(8),torch.zeros(20),torch.ones(2),1.,False,0.)
        r=River('zoned',self.rd,torch.ones(8),ttl=64)
        r.step(0,[q])
        r.step(32,[])
        self.assertLess(r.live[q.uid].detail,.33)
        self.assertIsNotNone(r.live[q.uid].state)
    def test_protected_overflow(self):
        q=Particle(0,1,torch.zeros(24),torch.zeros(8),torch.zeros(20),torch.ones(2),1.,True,1.)
        r=River('zoned',self.rd,torch.ones(8),limit=1)
        with self.assertRaises(BufferError):
            r.step(0,[q])
    def test_conditional_gradient(self):
        d=data(11,928,1,self.det,self.rd)
        gate=Gate()
        ix=d.feasible.int().argmax(-1)
        value=d.recovery+10*counterfactual(d,ix)
        logits=gate(d)
        pi=logits.softmax(-1)
        raw=(pi*value).sum()
        exact=torch.autograd.grad(raw,gate.weight,retain_graph=True)[0]
        baseline=(pi*value).sum(-1,keepdim=True)
        estimate=(logits.log_softmax(-1)*(pi*(value-baseline)).detach()).sum()
        centered=torch.autograd.grad(estimate,gate.weight)[0]
        torch.testing.assert_close(exact,centered,atol=2e-5,rtol=1e-4)
    def test_reorder(self):
        box=Inbox(50)
        a,b=self.buf[0,0],self.buf[0,6]
        self.assertEqual(box.receive(b,T),'accepted')
        self.assertEqual(box.receive(a,T+1),'accepted')
        self.assertEqual(len(box.view(T)),1)
        self.assertEqual(int(box.view(T+1)[0][SEQ]),int(a[SEQ]))
        self.assertEqual(Inbox(50,0).receive(a,T),'backpressure')
    def test_assignment_and_budget(self):
        c,base,feas=candidates(self.buf)
        q=c[:,PA]
        self.assertTrue((q[...,VALID].sum(-1)<=2).all())
        # Enumerating alternatives must charge the same budget per stream, even with padding.
        for r,v in zip(q,feas):
            self.assertEqual(len(r[v,:,VALID].sum(-1).unique()),1)
        check=deposit(q)
        for b in range(len(c)):
            for j in range(A):
                calc=sum((p[39]*p[COND] for p in q[b,j] if p[VALID]),torch.zeros(8))
                torch.testing.assert_close(check[b,j],calc)
    def test_counterfactual_rebuild(self):
        d=data(11,925,3,self.det,self.rd)
        ix=d.feasible.int().argmax(-1)
        val=counterfactual(d,ix)
        for s in range(S):
            j=d.feasible[0,s].nonzero().flatten()[-1]
            alt=ix.clone();alt[0,s]=j
            th=choice(d.stat,alt)[0].sum(0)*3/(2*S)
            loss=F.softplus(-(d.future[0]@th)*d.target[0]).mean()
            torch.testing.assert_close(val[0,s,j],-loss)
    def test_policy_does_not_read_target(self):
        d=data(11,950,2,self.det,self.rd)
        gate=Gate()
        with torch.no_grad():gate.weight.fill_(1.)
        a=gate(d); d.target.mul_(-1);d.stat.zero_();d.recovery.zero_()
        torch.testing.assert_close(a,gate(d))
    def test_expiry(self):
        q=Particle(0,1,torch.zeros(24),torch.zeros(8),torch.zeros(20),torch.ones(2),1.,True,1.)
        r=River('zoned',self.rd,torch.ones(8))
        r.step(0,[q])
        r.step(5,[])
        self.assertIsNotNone(r.live[q.uid].state)
        r.audit(q.uid)
        r.step(9,[])
        self.assertIsNone(r.live[q.uid].state)
        r.step(16,[])
        self.assertEqual(len(r.live),0)
    def test_structural_gradient(self):
        d=data(11,921,1,self.det,self.rd)
        z=d.stat[0,:,0].double()
        w=torch.ones(S,dtype=torch.double,requires_grad=True)
        theta=3*(w[:,None]*z).sum(0)/(2*S)
        loss=F.softplus(-(d.future[0].double()@theta)*d.target[0]).mean()
        g,partial=torch.autograd.grad(loss,(theta,w))
        torch.testing.assert_close(-partial,-3*(z@g)/(2*S))

if __name__=='__main__':unittest.main(verbosity=2)
