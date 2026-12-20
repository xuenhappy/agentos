"""Chapter 56. Matched replay and feedback rollout on a deterministic toy process."""
from dataclasses import dataclass
from math import isfinite
from kernel import control

SAMPLES=(.2,)*3+(.7,)*6+(.2,)*12
CUTS=("none","self","slow","direct","actuator","instant")

@dataclass(frozen=True)
class Row:
    k:int
    load:float
    spc:float
    ahc:float
    self_read:bool
    probe:bool
    request:float
    command:float
    actual:float


def run(cut="none",feedback=False,samples=SAMPLES):
    """Probe is a one-shot per excursion with re-arm at .2."""
    if cut not in CUTS:
        raise ValueError("unknown cut")
    actual=slow=0.
    ready=True
    probe=False
    for k,base in enumerate(samples):
        if not isfinite(base) or not 0<=base<=1:
            raise ValueError("load")
        x=base
        if feedback:
            x=min(1.,max(0.,base-.25*actual+.03*probe))
        s,slow,_=control([x],[.1,.2,.3],slow,.5,actual)
        visible=cut!="self"
        probe=visible and ready and s>=.8
        if probe:
            ready=False
        elif visible and s<=.2:
            ready=True
        mod=s if cut=="instant" else slow
        req=(0 if cut=="direct" else .6*s)+(0 if cut=="slow" else .4*mod)
        cmd=actual+max(-.1,min(.1,req-actual))
        actual=0. if cut=="actuator" else cmd
        yield Row(k,x,s,slow,visible,probe,req,cmd,actual)


if __name__=='__main__':
    for feedback in (False,True):
        print("feedback",feedback)
        for cut in CUTS:
            rows=list(run(cut,feedback))
            print(cut,sum(r.probe for r in rows),*(round(v,5) for v in (
                rows[8].actual,rows[12].actual,sum(r.actual for r in rows[9:])*.5,
                sum(r.load for r in rows)*.5)))
