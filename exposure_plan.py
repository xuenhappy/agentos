"""Chapter 171. Peak bounds for a deterministic load model, with exact arithmetic."""
from fractions import Fraction as F
import json


def peak(p, rest, alpha=F(4,5), load=6, service=2):
    if type(rest)!=int or rest<0 or any(type(x) not in (int,F) or x<0 for x in (p,alpha,load,service)) or alpha>=1:
        raise ValueError('this example uses nonnegative exact data and contraction')
    for _ in range(rest):
        p=max(F(0),alpha*p-service)
    return alpha*p+load


def invariant(limit,rest,**params):
    return peak(limit,rest,**params)<=limit


def run(n,rest):
    x=F(6)
    values=[]
    for i in range(n):
        values.append(x)
        x=peak(x,rest)
    return values


if __name__=='__main__':
    print(json.dumps([dict(rest=r,first=[str(y) for y in run(5,r)],
                          bound=str(peak(10,r)),safe_in_model=invariant(10,r))
                      for r in range(4)],indent=2))
