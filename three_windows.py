"""Chapter 173. Lagged feedback and exact finite-window responses for an isolated linear example."""
from fractions import Fraction as F
import json


def delayed(n=10,k=F(6,5),lag=True):
    if type(n)!=int or n<0 or type(k) not in (int,F) or type(lag)!=bool:
        raise ValueError("invalid horizon, gain or observation mode")
    x=y=F(1)
    out=[x]
    for _ in range(n):
        y,x=x,x-k*(y if lag else x)
        out.append(x)
    return out


def sample(state,n,abc=(F(1,2),1,1),dt=F(1,4)):
    if type(n)!=int or n<0 or type(dt) not in (int,F) or not 0<dt<=1:
        raise ValueError("n counts steps, 0 < dt <= 1")
    if any(type(v) not in (int,F) for v in (*state,*abc)) or min(abc)<0:
        raise ValueError("use exact data and a nonnegative coupling")
    x,y,z=map(F,state)
    a,b,c=abc
    for _ in range(n):
        x,y,z=x+dt*(-x+a*z),y+dt*(-y+b*x)/4,z+dt*(-z+c*y)/16
    return x,y,z


def responses(n,d=F(1,10),**kw):
    if type(d) not in (int,F) or d<=0:
        raise ValueError("positive perturbation required")
    cols=[]
    for j in range(3):
        plus=sample([d*(i==j) for i in range(3)],n,**kw)
        minus=sample([-d*(i==j) for i in range(3)],n,**kw)
        cols.append(tuple((x-y)/(2*d) for x,y in zip(plus,minus)))
    return list(map(list,zip(*cols)))


if __name__=="__main__":
    print(json.dumps(dict(lagged=list(map(float,delayed())), now=list(map(float,delayed(lag=False))),
          initial_impulse={n:[[round(float(x),6) for x in r] for r in responses(n)] for n in (1,4,16,64)}),indent=2))
