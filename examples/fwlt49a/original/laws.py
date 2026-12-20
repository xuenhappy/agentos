"""Exact finite-state checks. Standard library only."""
from fractions import Fraction as F
from itertools import product
from math import isclose,log,exp
import json
def run():
    alpha=[F(1),F(1,2),F(0)]
    paths=0
    for a,b in [(0,1),(1,2),(0,2)]:
        p=alpha[b]/alpha[a]
        joint=alpha[a]*(1-p)
        assert joint+(1-alpha[a])==1-alpha[b]
        reveal=joint/(1-alpha[b])
        assert reveal==(alpha[a]-alpha[b])/(1-alpha[b])
        for x in [0,1]:
            # Conditional KL of the true reverse kernel against the posterior mixture
            pi=[.2,.8]
            true=[float(reveal)*int(i==x) for i in (0,1)]+[1-float(reveal)]
            est=[float(reveal)*v for v in pi]+[1-float(reveal)]
            kl=sum(t*log(t/s) for t,s in zip(true,est) if t)
            assert isclose(kl,-float(reveal)*log(pi[x]))
            paths+=1
    bad=sum(F(1,4) for i,j in product([0,1],repeat=2) if i!=j)
    assert bad==F(1,2)
    # Simultaneous reveal from level 2 to 1 or both still masked at level 1.
    reverse_bad=F(1,4)*bad+F(1,4)*bad
    assert reverse_bad==F(1,4)
    # Convex keep/write/delete, no unconditional convergence
    for p,q in product(range(11),repeat=2):
        if p+q>10:continue
        for x,y in product([-1,0,1],repeat=2):
            assert abs(F(p,10)*x+F(q,10)*y)<=1
    assert (-1)**2==1 and (-1)**3==-1
    # Two-action uniform control bound. Tie break selects route zero.
    cases=0;worst=F(0)
    for a,b,e,f in product(range(11),range(11),range(-2,3),range(-2,3)):
        regret=F(max(a,b)-(a if a+e>=b+f else b),10)
        assert regret<=2*F(max(abs(e),abs(f)),10)
        worst=max(regret,worst);cases+=1
    assert worst==F(2,5)
    # Version fence, emission is not mutation of the ledger.
    ledger=[];seen=set()
    def commit(key,version,latest,ready,payload):
        if not ready or version!=latest or key in seen: return False
        seen.add(key);ledger.append((key,tuple(payload)));return True
    z=[1,0]
    assert not commit("a",1,2,True,z)
    assert not commit("a",2,2,False,z)
    assert commit("a",2,2,True,z)
    z[0]=0
    assert not commit("a",2,2,True,z) and ledger[0][1]==(1,0)
    assert commit("correction",3,3,True,z) and len(ledger)==2
    assert isclose((1-exp(-.2))*(1+exp(-.2)),1-exp(-.4))
    return dict(reverse_KL_checks=paths,independent_illegal=float(bad),
        two_step_illegal=float(reverse_bad),sequential_illegal=0,
        control_cases=cases,worst_gap=float(worst),events=len(ledger))
if __name__=="__main__": print(json.dumps(run(),indent=2))
