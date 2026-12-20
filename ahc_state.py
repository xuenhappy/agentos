"""AHC chapter 55. Piecewise-constant influences, synchronous frozen coupling."""
from dataclasses import dataclass
from math import expm1, fsum, isfinite

AR,TH,ED,FG,RE,SA,TR,US=range(8)
N=8
# target row, source column, coupling
COUPLING=((AR,TH,.25),(AR,FG,-.2),(ED,RE,.1))
RISE=(.5,1.,2.,8.,2.,8.,20.,1.)
FALL=(1.,4.,2.,12.,4.,12.,30.,4.)


def _unit(xs):
    xs=tuple(xs)
    if len(xs)!=N or not all(0<=x<=1 for x in xs):
        raise ValueError("expected eight unit interval values")
    return xs


@dataclass(frozen=True)
class Sample:
    time: float=0.
    a: tuple=(0.,)*N
    alert: bool=False


def step(last, end, drive, rise=RISE, fall=FALL, edges=COUPLING, off=.35, on=.7):
    """Drive applies to [last.time,end). All times in the same clock domain."""
    old=_unit(last.a)
    delta=end-last.time
    if not isfinite(delta) or delta<=0 or not 0<=off<on<=1:
        raise ValueError("time or hysteresis")
    if not all(len(t)==N and all(isfinite(v) and v>0 for v in t)
               for t in (rise,fall)):
        raise ValueError("time constant")
    z=list(_unit(drive))
    for i,j,w in edges:
        if (type(i) is not int or type(j) is not int
                or not 0<=i<N or not 0<=j<N or not isfinite(w)):
            raise ValueError("edge")
        z[i]+=w*old[j]
    if not all(map(isfinite,z)):
        raise ArithmeticError("overflow")
    a=[]
    for x,r,up,down in zip(old,z,rise,fall):
        y=max(0.,min(1.,r))
        rate=-expm1(-delta/(up if y>x else down))
        a.append(x+rate*(y-x))
    a=_unit(a)
    return Sample(end,a,a[TH]>off if last.alert else a[TH]>=on)


def requests(s):
    """Modulation only. Output has no actuator handle."""
    a=_unit(s.a)
    return dict(alert=s.alert, readiness=a[AR],
                verification=a[US], investment=a[ED]*(1-a[FG]))


def distance_loss(a, bounds):
    a=_unit(a)
    bounds=tuple(bounds)
    if len(bounds)!=N or not all(0<=lo<=hi<=1 for lo,hi in bounds):
        raise ValueError("bounds")
    return fsum(max(lo-x,x-hi,0)**2 for x,(lo,hi) in zip(a,bounds))


if __name__=='__main__':
    state=Sample()
    for t in range(1,10):
        state=step(state,t,(.25,float(t<=2),.8,.45,.65,.4,.7,.2))
        print(t, round(state.a[TH],5), state.alert,
              round(state.a[AR],5),round(state.a[FG],5))
