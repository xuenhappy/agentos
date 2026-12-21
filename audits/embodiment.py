#!/usr/bin/env python3
"""AgentOS 第104至131章及附录A至H，独立数值复算。"""
import math as m
from math import isclose as near
from itertools import product

# 第104章
# 热压、门宽和一拍延迟特征根
import cmath
assert near((78-40)/50+.2*.3,.82)
for width,gap in ((.85,.15),(1.03,-.03)):
    assert near(1.1-width-.1,gap)
for ds,want in [([0,0,0,.8],.56),([.4]*4,.64)]:
    assert near(.4*ds[-1]+.3*sum(ds),want)
for k in (0,.32,1.99,2,2.1):
    radius=max(abs((.8+s*cmath.sqrt(.64-2*k))/2) for s in [-1,1])
    assert (radius<1)==(k<2)

# 第105章
assert .01+6*m.sin(.005)<.04
assert near(.49-.01-(.45+.01),.02)
assert [71+2*(e+2) for e in (3,1)]==[81,77]
# 门开角旧值的原像
assert {a>=60 for a in range(91) if a>5}=={True,False}


# 第106章
# 两条轨迹、两条观测，-1 表示漏检
pairs=[q for q in product((-1,0,1),repeat=2) if q[0]<0 or q[0]!=q[1]]
assert len(pairs)==7
for p in pairs:
    forbidden={q for q in pairs if any(q[i]!=j for i,j in enumerate(p) if j>=0)}
    force={q for q in pairs if any(q[i]>=0 for i,j in enumerate(p) if j<0)}
    alt=forbidden|force
    assert alt==set(pairs)-{p}
def cost106(q):
    return sum(abs(x-[.22,.79][i]) for x,i in zip([.8,.2],q))
assert near(cost106((0,1)),1.17) and near(cost106((1,0)),.03)
assert near(sum(min(.5*a,.5*b) for a,b in ((.1,.9),(.9,.1))),.1)
assert near(m.hypot(2-1.5,-1+1.5),m.sqrt(.5))

# 第107章
# 逻辑函数与无驱动段
assert [round(1/(1+m.exp(-x)),3) for x in (-1.3,2)]==[.214,.881]
assert [round(-.05+.3*v,3) for v in (.5,.1)]==[.1,-.02]
assert .9**22<.1<.9**21
assert [round(.9*m.exp(-20/t),3) for t in (10,40)]==[.122,.546]

# 第108章
# 直接枚举百分位上的最坏误差、三秒费用与重投影
assert min(max(abs(i-20),abs(i-80)) for i in range(101))==30
c108=[2,1,1]
r108=[10+80*w/(6*c) for w,c in zip((4,1,1),c108)]
assert [round(3*r) for r in r108]==[110,70,70]
assert near(sum(c*r for c,r in zip(c108,r108)),120)
assert near(m.dist((1,-2),(2,1)),m.sqrt(10))

# 第109章
# 同一份标定计一次
for extra,want in [(0,8),(1,7)]:
    assert max(7*x+4*y+4*z for x,y,z in product([0,1],repeat=3)
               if 2*x+y+z+extra*max(y,z)<=2)==want
assert [round(.2+.6*m.exp(-t/2),3) for t in (1,2,4)]==[.564,.421,.281]
assert [5+3+2+18+2+6*n for n in (1,2)]==[36,42]

# 第110章
# 滑台逐拍枚举离散动作，核对末速条件
states={(0,0)}
for h in range(1,9):
    states={(x+v+u,v+u) for x,v in states for u in (-1,0,1) if abs(v+u)<=2}
    assert max(x for x,v in states if not v)==sum(min(i,2,h-i) for i in range(1,h+1))
assert 2*.6**6<=.1<2*.6**5
assert [round(.4*d,2) for d in (2,1.4,1.2)]==[.8,.56,.48]
assert near(.1*.5*(2.4-2)*2,.04)
assert round(1+.1*m.log2(.1)+.9*m.log2(.9),3)==.531

# 含零残差的三值序列，逐窗将双端队列与重新计长比较
from collections import deque
from itertools import groupby
def check110(data,width):
    runs=deque();candidates=deque()
    for i,x in enumerate(data):
        start=i-width+1
        if runs and runs[0][1]<start:
            runs.popleft()
            if candidates and candidates[0]==runs[0]:
                candidates.popleft()
        if x:
            if runs and runs[-1][1]==i-1 and data[i-1]==x:
                runs[-1]=(runs[-1][0],i)
            else:
                if len(runs)>=2:
                    a,b=runs[-1]
                    while candidates and candidates[-1][1]-candidates[-1][0]<=b-a:
                        candidates.pop()
                    candidates.append((a,b))
                runs.append((i,i))
        ends=[runs[0],runs[-1]] if runs else []
        if candidates:ends.append(candidates[0])
        got=max((b-max(a,start)+1 for a,b in ends),default=0)
        want=max((len(list(g)) for v,g in groupby(data[max(start,0):i+1]) if v),default=0)
        assert got==want
for row110 in product((-1,0,1),repeat=7):
    for width in range(1,8):check110(row110,width)

# 第111章
assert near(.08/(.08+.19),8/27)
for p,want in ((0,36/37),(.5,.76/.87),(1,.8)):
    a=.8*(.9+.1*p)
    assert near(a/(a+.2*(.1+.9*p)),want)
assert [x for x in range(26,39) if x-1>=37 and x+1<=38]==[]
assert [x for x in range(26,39) if x-1>=37 and x+1<=42]==[38]

# 第112章
def h112(x):
    return -x*m.log2(x)-(1-x)*m.log2(1-x)
assert [round(1-h112(x)-cost,3) for x,cost in [(.5,.02),(.25,.03),(.1,.22)]]==[-.02,.159,.311]
assert round(h112(.92)-.14*h112(23/35)-.86*h112(207/215),3)==.075
assert [round(sum(a*b for a,b in zip((.3,.1,.2,.25,.15),row)),3) for row in
        [(.3,.6,.4,1,.4),(.8,.5,.9,.5,.6),(.2,.9,.7,.1,.8)]]==[.54,.685,.435]

# 第113章
assert sum(1+4*(i==j) for i in range(10) for j in range(10))==140
assert 10*(1+4)==50
assert next(t for t in range(21) if 7*t+9*(56-t)<480)==13
assert near(.6*1.6,.96) and near(34-.9*36,1.6)
assert near(min(.3/.05,.2/.1),2) and near(min(.3/.05,.05/.1),.5)

# 第114章
assert [12*g+60*e+3 for g,e in [(2,.05),(.5,.05),(.25,.5)]]==[30,12,36]
assert near(1-.97**2,.0591)
assert [l*min(6,60//p) for l,p in [(1,5),(4,10),(4,40)]]==[6,24,4]
assert max(4*c+f for c,f in product(range(2),range(7)) if c+f<=6 and 40*c+5*f<=60)==8
assert .38<.12/.3<.43 and m.ceil(2.3/.4)==6
assert [min(max(abs(60+u+w+e) for e,w in product((-err,err),(-30,30))) for u in range(-80,81)) for err in (25,15)]==[55,45]

# 第115章
assert near((9/2**4)/(1+9/2**4),.36)
assert all(near(.89-.01-.2*d/2,val) for d,val in [(1,.78),(.25,.855)])
assert (8-10)*(.5-1)==1 and .5*8-10==-6
assert sum((r-1)**2 for r in (2,2,-2,2))/4==3

# 第116章
assert sum([4,3,2,3,12])==24 and 24+18>40
for limit,y in [(100,20),(10,10)]:
    assert min((i*i+4*j*j,i,j) for i,j in product(range(101),range(limit+1)) if i+j>=100)[1:]==(100-y,y)
assert min((100-i)**2+(100-j)**2 for i,j in product(range(101),repeat=2) if i+j<=100)==5000
assert near(1+2.2**2,5.84)
def commit116(generation,held):
    intervals=[(-3,3),(-1,2),(0,4)]
    lo=max(v for v,_ in intervals)
    hi=min(v for _,v in intervals)
    return min(hi,max(lo,2.6)) if lo<=hi and generation==held else None
assert commit116(7,8) is None and commit116(8,8)==2

# 第117章
assert near((11*.25+2.5)/12,.4375)
assert (40+4*20)/5==24 and round(.1**.1,3)==.794
assert near(.60+.04*.5-.10,.52) and near(.66-.52,.14)
for eta in (.1,.4,1):
    # 逐组枚举真值倒数漂移和测量误差的符号
    for signs in product((-1,1),repeat=8):
        r,a=.8,.83
        for i in range(4):
            a=(1-eta)*a+eta*(r+.02*signs[2*i])
            r+=.01*signs[2*i+1]
            assert abs(a-r)<=max(.03,.01/eta+.02)+1e-12

# 第118章
assert .9**29<=.05<.9**28 and round(.95**29,3)==.226
assert [round(sum(m.comb(200,i)*(1-p)**i*p**(200-i) for i in range(13)),3) for p in (.9,.95)]==[.032,.796]
assert near((1.16-.8*1.18)/.2,1.08) and near((1.26-.8*1.22)/.2,1.42)
assert near(1.26-.8*1.22-.2*1.4,.004)
assert [2*(k+b)+abs(k-b) for k,b in [(1,1),(1,0),(0,0)]]==[4,3,0]

# 第119章
def drift119(series):
    p=n=k=0
    held=False
    for r in series:
        p=max(0,.75*p+r-.2)
        n=max(0,.75*n-r-.2)
        if max(p,n)>=1:
            held=True
        k=k+1 if held and max(p,n)<.4 else 0
        yield p,n,k
for sign in [-1,1]:
    rows=list(drift119([sign*.6]*4+[0]*4))
    assert all(near(max(row[:2]),s,abs_tol=1e-10) for row,s in zip(rows,[.4,.7,.925,1.09375,.6203125,.265234375,0,0]))
    assert [r[2] for r in rows]==[0,0,0,0,0,1,2,3]
assert near(max(max(r[:2]) for r in drift119([.6,-.6]*4)),.4)
assert near(.95**2,.9025) and 58+12*36<500<58+12*37
assert round(.8**8,3)==.168

# 第120章
from fractions import Fraction as F120
def plan120(x,b):
    return min(range(-2,3),key=lambda u: ((x+b*u)**2,abs(u),u))
def table120(b):
    return [plan120(x,b) for x in range(-6,7)]
table=table120(1)
assert table==[max(-2,min(2,-x)) for x in range(-6,7)]
for j in range(1,61):
    b=F120(j,30)
    assert (table120(b)==table)==(F120(2,3)<=b<F120(4,3))
def execute120(x,drift,compiled):
    trail=[]
    for _ in range(8):
        if not x:
            return 'done',trail
        u=table[x+6] if compiled else plan120(x,1)
        pred=x+u
        y=pred+(0 if trail else drift)
        trail.append((x,u,pred,y))
        if abs(y)>6 or abs(y-pred)>1:
            return 'handoff',trail
        x=y
    return 'timeout',trail
total=0
for x,w in product(range(-6,7),range(-1,2)):
    status,trail=execute120(x,w,True)
    assert (status,trail)==execute120(x,w,False)
    assert status=='done' and len(trail)<=4
    total+=len(trail)
assert total==80 and total*5==400 and 13**10==137858491849
assert execute120(5,3,True)==('handoff',[(5,-2,3,6)])
assert round(1-.999**1000,3)==.632

# 第121章
assert near(-((1-3*.8)**4),-3.8416) and near(-(.2**4),-.0016)
def interaction121(k):
    d={(a,b):k*(1+.25*a)*(1-.2*b)-1 for a,b in product((0,1),repeat=2)}
    return d[1,1]-d[0,1]-d[1,0]+d[0,0]
assert near(interaction121(1),-.05) and near(interaction121(1.1)-interaction121(1),-.005)
def switch121(pair,mode):
    x,y=pair
    return (2*y,0) if mode==0 else (0,2*x)
q121=(0,1)
for i in range(10):
    assert switch121(switch121(q121,i%2),i%2)==(0,0)
    q121=switch121(q121,i%2)
    assert max(q121)==2**(i+1)
assert near(.8*1.25**3,1.5625)

# 第122章
items122=[(4,9),(3,6),(3,6)]
for budget in range(12):
    dp=[0]*(budget+1)
    for cost,reward in items122:
        for k in range(budget,cost-1,-1):
            dp[k]=max(dp[k],dp[k-cost]+reward)
    assert dp[-1]==max(sum(r*f for (_,r),f in zip(items122,bits)) for bits in product([0,1],repeat=3)
                       if sum(c*f for (c,_),f in zip(items122,bits))<=budget)
    if budget==6: assert dp[-1]==12
def changes122(levels):
    high=low=0
    active=False
    for i,x in enumerate(levels,1):
        high=high+1 if x is not None and x>=6 else 0
        low=low+1 if x is not None and x<=3 else 0
        if (not active and high>=2) or (active and low>=3):
            yield i
            active=not active
levels=[2,6,5,6,7,5,6,3,2,3,2,8,2]
assert list(changes122(levels))==[5,10]
assert list(changes122([7,7,2,None,2,2,2]))==[2,7]
assert sum((a>=6)!=(b>=6) for a,b in zip([0]+levels,levels))==8
for lx in (0,.5,1):
    # 数值求积与积分因子公式比较，窗口长度取一
    assert abs(sum(m.exp(lx*(1-(i+.5)/1000))*(i+.5)/1e6 for i in range(1000))
               -((m.exp(lx)-1-lx)/lx**2 if lx else .5))<1e-6

# 第123章
# 帧积压、堆高总和与两段不可区分的执行经历
assert 60/(20-15)==12 and 60/15==4 and 20*.5/(25-20)==2
for n in range(1,513):
    assert sum(n//(2**j) for j in range(1,n.bit_length()+1))<n
assert min(max(i,100-i) for i in range(101))==50

# 第124章
# 拆分、反馈、卸载、单槽提交
assert 10+3*45==145 and 5+30+5+75==115 and 5+30+1+15==51
x=[1,1]
for _ in range(6): x.append(x[-1]-x[-2])
assert x[2:]==[0,-1,-1,0,1,1]
for g in [-.1,0,.2,.25,.5,1,1.2]:
    rho=max(abs((1+s*cmath.sqrt(1-4*g))/2) for s in (-1,1))
    assert (rho<1)==(0<g<1)
assert all(((2+3*n)>(12+n))==(n>5) for n in range(9))
for events in product('rve',repeat=6):
    ver=pending=nr=nv=0
    for event in events:
        if event=='r' and not pending and not nv: nr+=1;pending=1;ver+=1
        elif event=='v' and pending:nv+=1;pending=0;ver+=1
        assert (ver,pending)==(nr+nv,nr-nv)

# 第125章
assert (900+100*3)/1000==1.2
assert [(10+u-16)**2+(u-6)**2 for u in range(5)]==[72,50,32,18,8]
for coeff,expected in [(0,(0,2,1)),(.05,(1.8,1,.2))]:
    f=lambda u:10+u-coeff*u*u
    assert all(near(a,b) for a,b in zip((16-f(6),f(6)-f(4),f(4)-13),expected))
times=[100,104,113,116,120,132,135]
assert [b-a for a,b in zip(times,times[1:])]==[4,9,3,4,12,3] and times[-1]-times[0]==35

# 第126章
# 共同动作与编码、收益窗口
sets126=[{0,1},{2},{0},{1,2}]
assert not sets126[0]&sets126[1] and not sets126[2]&sets126[3]
assert sets126[0]&sets126[2]=={0} and sets126[1]&sets126[3]=={2}
assert not sets126[0]&sets126[2]&{2}
assert 3+19*4==79 and 3+12+7*4==43 and [79-(4+12*i+32) for i in (3,4)]==[7,-5]
assert near(1/(1/30+1/2),1.875)
def gain126(t,probe=0):
    return (120+30*probe)/m.log(2)*(1-2**(-t/10))-3*probe*t-60
assert [round(gain126(t),3) for t in (5,10,30)]==[-9.293,26.562,91.483]
assert near(gain126(-10*m.log2(1-m.log(2)/2)),0,abs_tol=1e-12)
assert gain126(6.65,1)<0<gain126(6.66,1)
assert gain126(49,1)>0>gain126(50,1) and round(gain126(50,1),2)==-.36

# 第127章
loads127=(4,5,6,7,6,8,5,9,6,7)
def score127(i,e):
    right=sum((a>=7)==(a>=(7 if j>=4 and (i or e) else 5)) for j,a in enumerate(loads127))
    return right*10-10-2*i-6*e
assert [score127(i,e) for i,e in product((0,1),repeat=2)]==[40,64,68,62]
assert [30*n-180-50*((n-1)//4) for n in (7,8,9,10,13)]==[-20,10,-10,20,60]
pairs127=[(v,x) for v,xs in enumerate(((1,2,1,3,4,2),(1,2,5,1,5,2)),1) for x in xs]
assert (9*len(pairs127),24+8*len(set(pairs127)),36+14*len({v for v,x in pairs127}),36+14+8*sum(v*x!=x for v,x in pairs127))==(108,80,64,98)
assert near(-.03*(1-3/13)+.10*3/13,0,abs_tol=1e-12)

# 第128章
assert 10000*(4*(64+64+6)+9)==5450000
vectors128=[(1,0),(.8,.6),(.6,.8),(0,1)]
for n,ss in enumerate([0,.2,32/75,1.12],1):
    mu=[sum(q)/n for q in zip(*vectors128[:n])]
    assert near(sum(m.dist(q,mu)**2 for q in vectors128[:n]),ss)
assert near(1.12-4*(.36+.16)/3,32/75)
assert near(.1+.18,.28) and near((15/16)**16,.356,abs_tol=.0005)
for eps,h in zip((0,1,3),(1.39,2.80,5.78)):
    assert round(m.log(2)/(.1+.4*m.exp(-eps)),2)==h
for p,d in ((.7,9),(.3,1)):
    assert near((p/d)*(d/(p*10)),.1)

# 第129章
# 无需显式模型参数，按两工况的预测误差直接递推
import random
from statistics import fmean
assert round(m.exp(-.6)+.2*m.exp(-.4)+.1*m.exp(-.1),5)==.77336
def residual_walk129(seed,variant):
    rng=random.Random(seed)
    a,b=-2.,1.
    masses=[0.,0.]
    queue=[]
    losses=[]
    steps=0
    bsq=[]
    for t,k in enumerate([0]*4+[2]+[0]*7+[1]*12,1):
        # X不训练，但占用FIFO槽位及一次蒸发周期
        queue.append(k)
        if variant in (8,24):queue=queue[-variant:]
        masses=[w*m.exp(-.05*(1+m.exp(-err**2)))+(k==r)
                for r,(w,err) in enumerate(zip(masses,(a,b)))]
        if k==2:continue
        losses.append((a,b)[k]**2)
        for j in range(4):
            selected=k
            if j and variant in (8,24):
                selected=rng.choice([q for q in queue if q<2])
            if j and variant==-1:
                w0=masses[0]*(a*a+.1)
                w1=masses[1]*(b*b+.1)
                selected=int(rng.random()>=w0/(w0+w1))
            if selected==0:a,b=.7*a,b-.24*a
            else:a,b=a-.24*b,.7*b
            steps+=1
        if t==12:old=a*a
        if t>12:bsq.append(b*b)
    assert steps==92
    finish=next((j for j in range(3,13) if max(bsq[j-3:j])<=.04),13)
    return fmean(losses),a*a-old,1.125*(a*a+b*b),finish
for variant,want in [(0,(.49645,4.3264,4.8672)),(8,(.84272,1.43728,1.61694)),
                     (-1,(.76824,.12901,.19015)),(24,(1.02464,.20226,.27693))]:
    rows=[residual_walk129(i,variant) for i in range(32)]
    assert tuple(round(fmean(col),5) for col in list(zip(*rows))[:3])==want
    if variant!=24:assert sum(r[-1]<=12 for r in rows)==(1 if variant==-1 else 32)

# 第130章
# 以有效系数为目标做同步梯度更新
a,b=1.,0.
errors130=[]
for j in range(8):
    e=a*b-2
    a,b=a-.25*b*e,b-.25*a*e
    errors130.append(abs(2-a*b))
for j,v in [(1,1.5),(2,.9609375),(4,.051711),(6,4.60e-6),(8,5.82e-10)]:
    assert near(errors130[j-1],v,rel_tol=.001)
assert near((.5*(.51-2)**2-.5*(.49-2)**2)/.02,-1.5)
for x,y in product(range(-2,3),repeat=2):
    xp,yp=y,x
    assert x+2*y==yp+2*xp
assert (8*2+2*10)/10==3.6 and 4*7<30<4*8

# 第131章
# 时间似然、增益、窗口最优匹配
assert round(2.4-m.log(.5)-m.log(.8),6)==3.316291
z=0
for _ in range(25):z-=.2*(4*m.exp(z)-1)
assert round(m.exp(z),6)==.250581 and round(2*(4*m.exp(z)-z),6)==4.772594
assert round(2*m.log(1000),5)==13.81551
assert round((1-m.exp(-.2))*m.exp(-.1),4)==.1640
from itertools import combinations,combinations_with_replacement
def match131(events,windows,greedy):
    if not events or not windows:return 0
    t=events[0]
    choices=[j for j,(lo,hi) in enumerate(windows) if lo<=t<hi]
    if not choices:return match131(events[1:],windows,greedy)
    if greedy:choices=[min(choices,key=lambda j:windows[j][1])]
    return max([1+match131(events[1:],windows[:j]+windows[j+1:],greedy) for j in choices]+
               ([] if greedy else [match131(events[1:],windows,False)]))
for windows in combinations_with_replacement(list(combinations(range(4),2)),3):
    for events in combinations_with_replacement(range(4),3):
        assert match131(events,windows,True)==match131(events,windows,False)

# 附录A
rowsA=((1,0,1),(1,1,0),(0,0,1))
assert list(map(sum,rowsA))==[2,2,1] and list(map(sum,zip(*rowsA)))==[2,1,2]
assert {s-f for s,f in product((-1,0,1),repeat=2)}==set(range(-2,3))

# 附录B
assert 365*24*3600*1000==31536000000
assert round(.4+1.6*m.exp(-5),3)==.411
for b in range(2,7):
    assert min(6-b,b-2)>=0 and 6-b+b-2==4 and 2<=8-b<=6
assert [sum(w*n for w,n in zip((2,5,3),row))/100 for row in ((10,8,2),(10,9,7),(10,9,3))]==[.66,.86,.74]

# 附录C
assert 12-9==3<4 and 14-8==6>5 and (76+8)/100==.84
assert round((1-2*1.2+2*1.2**2)**4,8)==4.79785216
assert max(n for n in range(20) if 8+2*n+n*(n-1)//2<=24)==4
n=add=out=0
for i in range(1,100):
    for j in range(2*i):
        n+=1;add+=j<i;out+=j>=i
        assert i*(i-1)<n<=i*(i+1) and add+out==n and 0<=add-out<=i
    assert add==out

# 附录D
a=0;gain=[]
for signal in [1,1,0]:
    a=.75*a+.25*signal;gain.append(1-.5*a)
assert gain==[.875,.78125,.8359375] and 97+2+3==102 and 97-12+2==87
from functools import lru_cache
xD=tuple((p,v,a,p*v) for p,v,a in product((0,1),repeat=3))
qD=[b*(1+a) for p,v,a,b in xD]
assert len({(b*(a+1),v*(a+1),p*(a+1),a+1) for p,v,a,b in xD})==8
timesD=(1,3,2,3);slotsD=(1,3,2,5)
@lru_cache(None)
def treesD(S):
    labels={qD[i] for i in S}
    if len(labels)==1:return (next(iter(labels)),)
    result=[None]
    for j in range(4):
        left,right=[tuple(i for i in S if xD[i][j]==v) for v in (0,1)]
        if left and right:
            result.extend((j,a,b) for a in treesD(left) for b in treesD(right))
    return tuple(result)
def scoreD(tree):
    mask=total=covered=worst=peak=0
    for i,x in enumerate(xD):
        t=tree;steps=elapsed=0
        while isinstance(t,tuple):
            j=t[0];mask|=1<<j
            elapsed+=timesD[j];peak=max(peak,steps+slotsD[j])
            steps+=1;t=t[1+x[j]]
        if t is not None:
            assert t==qD[i]
            covered+=1
        total+=elapsed;worst=max(worst,elapsed)
    return (mask,worst,peak,-covered,total)
@lru_cache(None)
def dpD(S,mask,d,m):
    if len({qD[i] for i in S})==1:return -len(S),0
    best=(0,0)
    for j in range(4):
        if not (mask>>j)&1 or timesD[j]>d or slotsD[j]>m:continue
        parts=[tuple(i for i in S if xD[i][j]==v) for v in (0,1)]
        if all(parts):
            (h0,t0),(h1,t1)=[dpD(s,mask^(1<<j),d-timesD[j],m-1) for s in parts]
            best=min(best,(h0+h1,t0+t1+len(S)*timesD[j]))
    return best
allD=tuple(range(8))
scoresD=list(map(scoreD,treesD(allD)))
assert len(scoresD)==95
for mask,d,mD in product(range(16),range(8),range(7)):
    best=min((h,t) for f,w,p,h,t in scoresD if (f&mask)==f and w<=d and p<=mD)
    assert best==dpD(allD,mask,d,mD)
assert [dpD(allD,15,*dm) for dm in ((5,4),(5,5),(6,3),(6,4))]==[(-6,20),(-8,28),(-8,36),(-8,24)]

# 全部许可时逐格与文中预算图比较，再对八种输入逐一核对叶节点证据
for d,mD in product(range(8),range(7)):
    h,t=dpD(allD,15,d,mD)
    if 1<=d<=6 and mD:
        expectedD=(-4,8)
        if d==3 and mD>=5:expectedD=(-6,24)
        if d>=4 and mD==3:expectedD=(-6,28)
        if d>=4 and mD>=4:expectedD=(-6,20)
        if d>=5 and mD>=5:expectedD=(-8,28)
        if d>=6 and mD>=3:expectedD=(-8,36) if mD==3 else (-8,24)
        assert (h,t)==expectedD
    pickD=next(tD for tD,(_,w,p,a,b) in zip(treesD(allD),scoresD)
               if w<=d and p<=mD and (a,b)==(h,t))
    for i,x in enumerate(xD):
        candidatesD=set(allD)
        node=pickD
        while isinstance(node,tuple):
            j=node[0];node=node[1+x[j]]
            candidatesD={r for r in candidatesD if xD[r][j]==x[j]}
        possible={qD[r] for r in candidatesD}
        assert i in candidatesD and (node==qD[i] if len(possible)==1 else node is None)
# 附录E
assert [round(1/(1+m.exp(-x)),4) for x in (-1.5,2.1)]==[.1824,.8909]
scoresE=[sum(x*y for x,y in zip(row,(2,3,3,1,1))) for row in ((10,1,6,8,10),(6,10,10,6,5),(7,8,7,4,2))]
assert scoresE==[59,83,65]
assert max((sum(x*y for x,y in zip(row,scoresE)),row) for row in product((0,1),repeat=3) if sum(x*y for x,y in zip(row,(3,4,2)))<=6)==(148,(0,1,1))
assert .01*100**2-1==99
assert [sum(v for k,v in ((2,0),(5,1),(8,0),(10,1)) if k<t)/n for t,n in ((9,3),(12,4))]==[1/3,1/2]

# 附录F
assert 8+3.5+1+2*3/8==13.25 and round(8+3.5+1+2+2*m.log2(7),4)==20.1147
def budgetF(n,m,r):return (8*n+2*m,m,2*n+m+3*r,4*r,r)
assert [budgetF(8,mF,r) for mF,r in ((7,3),(7,8),(7,1),(28,8))]==[(78,7,32,12,3),(78,7,47,32,8),(78,7,26,4,1),(120,28,68,32,8)]
assert 30-16-18+12==8
edgesF=((0,1),(1,2),(2,3),(4,2))
seenF={0,4}
for _ in range(2):seenF|={y for x,y in edgesF if x in seenF}
assert seenF==set(range(5))

# 附录G
assert sum(i<=9<i+10 for i in range(0,12,2))==5
assert sum(i<11 and i+10>9 for i in range(0,12,2))==6
weightsG=[a*b for a,b in zip([10,40,10,35,5],[1,8,2,7,1])]
assert sum(weightsG)==600
weightsG=[a*b for a,b in zip(weightsG,[1,2,3,9,2])]
assert sum(weightsG)==2925 and round(weightsG[3]/2925,4)==.7538
assert round(1-.999**100,4)==.0952

# 附录H
# 观察延迟与控制延迟逐拍比较
for delay,peak,first in ((0,.03524,3),(1,.23992,17),(2,.46505,None),(3,.66427,None)):
    bH=[0.];fH=0.;gH=[0.]
    for step in range(40):
        fH=.8*bH[max(0,step-delay)]+.2*fH
        gH.append(.8*bH[step]+.2*gH[-1])
        assert fH==gH[max(0,step+1-delay)]
        bH.append(.9*bH[-1]+max(-.25,min(.25,-.7*fH))+.6*(step==0))
    assert round(-min(bH),5)==peak
    assert next((i for i in range(1,39) if max(map(abs,bH[i:i+3]))<.05),None)==first
assert near((.04+.8*.02)/(1-.8*.75),.14) and near((.02+.75*.04)/(1-.8*.75),.125)
# 读边集合和同拍冻结
def gateH(mode,width,k,state,box):
    d,p,o,h,z=state
    if mode==4:d=p=o=h=0.
    a,b=(-1,-1) if k<width else (1,1) if k<8 or k>=22 else (1,-1) if k<10 else (0,-1) if k==10 else (-1,-1)
    if mode!=5 and k in (20,21):a=b=0
    u=int(k==8);c=int(a!=b or not a)
    z=0. if mode==3 else .5*(z+c)
    g=.45 if mode==1 else .95 if mode==2 or c or u or z>.05 else .45
    halt=c or u or z>.2
    s=max(c,.5*abs(d-o))
    def update(q,cols):
        w=[m.exp(q*x) for x in cols]
        return (1-g)*q+g*sum(v*x for v,x in zip(w,cols))/sum(w)
    d,p,o,h=update(d,(a,b,d,o)),update(p,(s,u,p,h)),update(o,(d,o)),update(h,(s,p,h))
    assert max(abs(d),abs(o))<=1.0000001 and min(p,h,z)>=0 and max(p,h,z)<=1.0000001
    if not halt and a*o>0 and abs(o)>=.45:
        for name,l,r in [('A',0,8),('B',8,19),('C',20,31)]:
            if l<=k<r:box.setdefault(name,(k,a))
    if c and h>=.2:
        if 8<=k<11:box.setdefault('X',(k,h))
        if 20<=k<22:box.setdefault('Y',(k,h))
    return d,p,o,h,z
def replayH(mode,width,restart=False,stop=32):
    box={};states=[(0.,)*5]
    for k in range(stop):
        if restart and k==10:
            prior=box.copy();s=states[6]
            for j in range(6,10):
                s=gateH(mode,width,j,s,box)
                assert s==states[j+1] and prior==box
        states.append(gateH(mode,width,k,states[-1],box))
    return states[1:],box
for mode,width in product(range(6),range(9)):
    statesH,boxH=replayH(mode,width)
    assert (statesH,boxH)==replayH(mode,width,True)
    if not width:
        assert tuple(boxH.get(key,(-1,))[0] for key in 'ABCXY')==[(6,16,29,8,20),(6,-1,-1,8,20),(2,16,27,8,20),(6,-1,-1,8,20),(-1,-1,-1,8,20),(6,16,20,8,-1)][mode]
        def stableH(lo,hi,direction):
            return next((j for j in range(lo,hi-2)
                         if all(o*direction>=.45 and z<=.2 for _,_,o,_,z in statesH[j:j+3])),None)
        assert (stableH(11,20,-1),stableH(22,32,1))==[(16,29),(None,None),(16,27),(None,None),(None,None),(16,None)][mode]
    if mode==0:
        assert boxH.get('A')==((6,1) if not width else None if width<7 else (6,-1))
    if mode==2:
        assert boxH.get('A')==([(2,1),(5,1),(6,1)]+[(2,-1)]*6)[width]
statesH,boxH=replayH(0,0,stop=2048)
assert boxH==replayH(0,0)[1] and near(statesH[-1][2],1.)
assert round(statesH[8][2],5)==.68265 and near(statesH[8][3],.398019114996)
