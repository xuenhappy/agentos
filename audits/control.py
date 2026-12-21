"""《智能动力学与 AgentOS》核算练习。使用书中模型假设，数值均为构造例。"""
from math import *
from itertools import product, combinations
from fractions import Fraction as F
from statistics import mean, pstdev
def close(a,b,tol=1e-9):
    assert isclose(a,b,abs_tol=tol,rel_tol=tol),(a,b)

# 第20章
# 高度取整数，读出须属于相同的决策区。用从左向右的最远覆盖求组数。
def cover20(lo,hi,eps):
    count=0
    while lo<=hi:
        r=min(hi,lo+eps)
        lo=r+eps+1
        count+=1
    return count
assert [cover20(0,30,e) for e in range(3)]==[31,11,7]
assert cover20(0,18,1)+cover20(19,30,1)==11
assert 1+cover20(1,18,2)+cover20(19,30,2)==8
assert [a+2*b+c for a,b,c in [(12,9,3),(20,2,2),(6,15,1)]]==[33,26,37]
assert (20+120)-(32+72+10+8+6)==12
def check20():
    groups=[[(3,0),(0,4)],[(1,3),(2,2)],[(1,2),(5,0)]]
    d=[0]*9
    for row in groups:
        d=[min((d[b-l]+s for l,s in row if l<=b),default=inf) for b in range(9)]
    for b,val in enumerate(d):
        assert val==min((sum(s for l,s in a) for a in product(*groups)
                         if sum(l for l,s in a)<=b),default=inf)
check20()
assert abs(sum(comb(7,k)*.25**k*.75**(7-k) for k in range(8)
               if 24+28+16*k<84)-.445)<.0005
assert 8+10*.7==15

# 第21章
# 沉降门槛、模块编码、迟滞与三期路径
assert [500//(8-30*p)+1 for p in [F(1,10),F(1,5)]]==[101,251]
p21=sum(comb(101,k)*F(9,10)**(101-k)/10**k for k in range(11))
assert round(float(p21),4)==.5700
assert [90+20*7+20*k for k in (5,14)]==[330,510]
assert [sum(min(150,r)*5-500 for r in rates) for rates in [(120,120),(240,0)]]==[200,-250]
def policy21(b):
    return max(x*b[0]+y*b[1]-14*x-14*(not x and y)-6*(x and not y)
               for x,y in product(range(2),repeat=2))
assert policy21([9,9])==4 and policy21([16,-10])==0
def check21(g):
    costs=((3,5),(9,2),(8,3))
    d=[3,inf]
    for t in range(2):
        d=[costs[t+1][b]*g**(t+1)+min(d[a]+4*(a!=b)*g**t for a in range(2))
           for b in range(2)]
    seq={(x,y):3+4*x+(costs[1][x]+4*(x!=y))*g+costs[2][y]*g*g
         for x,y in product(range(2),repeat=2)}
    assert d==[min(seq[x,y] for x in range(2)) for y in range(2)]
    return d
assert check21(1)==[20,12] and min(check21(1)[0],check21(1)[1]+4)==16
assert check21(.5)==[9.5,8.75]
assert [420*x-120*y-300*int(x or y) for x,y in product(range(2),repeat=2)]==[0,-420,120,0]

# 第22章
# 容量下界、低通过程、路由与候选选择
def queue22(seq):
    q=[0]
    for a in seq:
        q.append(max(0,q[-1]+a-10))
    return q
q22=queue22([12]*40)
assert (q22.index(20),q22.index(80))==(10,40)
assert max(queue22([12]*10+[8]*10))==20 and queue22([12]*10+[8]*10)[-1]==0
assert 12*11-10*13==2
p22=0
for _ in range(4):
    p22=.8*p22+.2*.4
close(p22,.23616)
assert [9*(2-4*p)-5 for p in (F(1,3),F(1,2))]==[1,-5]
close(3/(1+.2*3),1.875)
assert [min(c for e,c in zip([25,15,10,8,2,6],[1,2,4,6,10,7]) if e<5*t)
        for t in (2,1)]==[6,10]

# 第52章
# SPC 的报警、重复证据和分箱
from statistics import median
m52=median([3,4,4,5,6])
assert (median([7,8])-m52)/median(abs(x-m52) for x in [3,4,4,5,6])==3.5
prior52=.8*.1+.2*.8
def alarm52(k):
    return prior52*.82**k/(prior52*.82**k+(1-prior52)*.06**k)
close(alarm52(1),82/101)
assert .2<alarm52(1)<5/6<alarm52(2) and round(alarm52(2),3)==.983
assert round(.812*(1-.812)**2,4)==.0287
close(.3*.2+.7*abs(4/7-.8),.22)
assert round(2/3*exp(-.5),5)==.40435
assert max(map(mean,[(4,0),(0,4),(3,3)]))==3

# 第53章
# 固定候选检验温度导数与门牌示例
def temp53(T):
    z=[2,1,0]
    w=[exp(v/T) for v in z]
    p=[a/sum(w) for a in w]
    m=sum(v*q for v,q in zip(z,p))
    return -sum(q*log(q) for q in p),sum(q*(v-m)**2 for v,q in zip(z,p))/T**3
for T,h in zip((.5,1,2),(.441,.832,1.020)):
    H,d=temp53(T)
    close(d,(temp53(T+1e-5)[0]-temp53(T-1e-5)[0])/2e-5)
    assert round(H,3)==h
assert round(.9**2/(.9**2+2*.05**2),3)==.994
assert round(-.1*log(.05)-.9*log(.9),3)==.394
x53=[1,1]
for _ in range(6): x53.append(x53[-1]-x53[-2])
assert x53[:2]==x53[6:] and x53[:2]!=x53[3:5]
assert [a+b for a,b in zip((1,2,3,1),(6,1,2,4))]==[7,3,5,5]

# 第54章
# 两条限幅曲线，重试与有效队列的误差放大
close(1.89*.005/(.9-.89),.945)
for delay54,target54 in enumerate(([0,.6,.29,.0314,-.03524,-.02468,-.00699,.00067,.00162],[0,.6,.54,.236,-.0376,-.23992,-.236088,-.082156,.084334])):
    e54=f54=0
    for k54,ref54 in enumerate(target54):
        close(e54,ref54,6e-6)
        prev54,f54=f54,.8*e54+.2*f54
        e54=.9*e54+min(.25,max(-.25,-.7*(prev54 if delay54 else f54)))+.6*(k54==0)
def kl54(p,q):
    return sum(x*log(x/y) for x,y in zip(p,q))
P54,Q54,R54=(.2,.3,.5),(.4,.225,.375),(.4,.2,.4)
d54=[kl54(x,y) for x,y in [(R54,P54),(R54,Q54),(Q54,P54)]]
close(d54[0],sum(d54[1:]))
assert [round(v,8) for v in d54]==[.10690843,.0022588,.10464963]
assert .2+.8*.75**10<=.25<.2+.8*.75**9

# 第55章
# AHC 的时间权重、预期与威胁、唤醒
a55=0
for peak55 in (.393469,.538219,.591469):
    a55=a55*exp(-1)+1-exp(-.5)
    close(a55,peak55,5.1e-7)
assert .09*2/10<.04<.09*20/28
assert [round(.8*.95**k,3) for k in [10,5]]==[.479,.619]
close(12*(2/12)-(1+3*2/12),.5)
a55=t55=0
for k55,(refT,refA) in enumerate(zip([.63212,.86466,.6734,.52445,.40844,.31809,.24773,.19293,.15026],[.21617,.37292,.43633,.40718,.36832,.33163,.30028,.27447,.25353])):
    z55=.25+.25*t55-.09*(1-exp(-k55/8))
    a55+=(z55-a55)*(-expm1(-2 if z55>a55 else -1))
    t55=1-exp(-k55-1) if k55<2 else t55*exp(-.25)
    close(a55,refA,6e-6)
    close(t55,refT,5.1e-5 if k55==2 else 6e-6)
assert ceil(2+4*log((1-exp(-2))/.35))==6

# 第56章
# 体验轨迹，重放全通与四种干预
def run56(mode,feedback):
    a=v=p=0
    ready=True
    out=[]
    for k in range(21):
        d=.7 if 3<=k<=8 else .2
        x=min(1,max(0,d+feedback*(-.25*v+.03*p)))
        s=min(1,max(0,(x-.2)/.4))
        p=int(mode!=1 and ready and s>=.8)
        ready=s<=.2 or (ready and not p)
        a=s+(a-s)*exp(-.5/(1 if s>a else 4))
        r=.6*(mode!=3)*s+.4*(mode!=2)*a
        v=(mode!=4)*(v+min(.1,max(-.1,r-v)))
        out.append((p,v,x))
    return list(zip(*out))
for case56,row56 in enumerate([(1,.6,.23053,1.26249,3.05149),(0,.6,.23053,1.26249,3.03649),(1,.6,.2,.75,3.19312),(1,.38009,.23053,1.10883,3.13676),(1,0,0,0,3.615)]):
    p56,v56,_=run56(case56,False)
    x56=run56(case56,True)[2]
    for val56,ref56 in zip((sum(p56),v56[8],v56[12],sum(v56[9:])/2,sum(x56)/2),row56):
        close(val56,ref56,5.1e-6)
g56,q56=1.1,.5
for trace56,det56 in [(1+q56,q56+g56*(1-q56)),(1+q56-g56*(1-q56),q56)]:
    assert trace56**2<4*det56
assert q56<1<q56+g56*(1-q56)

# 第57章
# 社会绑定、三组统计、授权时点、回执更正
def danger57(p,z):
    return z*p/(z*p+1-p)
assert [round(danger57(p,z),3) for z in (2,1000) for p in (.02,.2)]==[.039,.333,.953,.996]
f57=.1
for _ in range(80):
    f57=exp(-.2)*(.8+(f57-.8)*exp(-.5))
assert (round(f57,3),round(f57*exp(.2),3))==(.512,.625)
for n57,p57,ref57 in [(4,3,.715717),(10,9,.830597),(10,1,.218654)]:
    close(.8*exp(-n57/4)+(1-exp(-n57/4))*(1+p57)/(2+n57),ref57,5.1e-7)
assert round((1-exp(-.5))*exp(-1),4)==.1447 and round(1-exp(-1.5),4)==.7769
close(1-.1*.9**4,.93439)
assert [sum(t<e for e in (20,10)) for t in (9,10,20)]==[2,1,0]
def yes57(t):
    return 1-(1-t)*exp(-.02)
bad57=.8*exp(-.4)
assert yes57(bad57)+(yes57(.8)-bad57)>yes57(yes57(.8))

# 第58章
# 枚举蓄水池结果、四十窗反馈
from collections import Counter
groups58=Counter()
for draws58 in product(range(3),range(4),range(5)):
    pool58=[1,2]
    for k58,j58 in enumerate(draws58,3):
        if j58<2: pool58[j58]=k58
    groups58[tuple(sorted(pool58))]+=1
assert len(groups58)==10 and set(groups58.values())=={6}
assert round(log(1+.1/.3)/.2,2)==1.44
for g58,n58,stop58,m58,peak58 in [(0,0,0,.01832,0),(.5,0,0,.01832,0),(1,19,0,1.04479,.52531),(2,23,12,1.09852,.59962),(4,24,14,1.11817,.59986)]:
    B=F58=r58=count58=rests58=pmax58=0
    m=1
    for k58 in range(40):
        B=exp(-.25)*B+(1-exp(-.25))*(1-r58)
        F58=exp(-.125)*F58+(1-exp(-.125))*r58
        r58=int(g58*B>=.55 and F58<.55)
        count58+=r58
        rests58+=F58>=.55
        pmax58=max(pmax58,F58)
        m=exp(-.1)*m+2*(1-exp(-.1))*r58
    assert (count58,rests58,round(m,5),round(pmax58,5))==(n58,stop58,m58,peak58)
assert round(.55*(1+exp(.25)),5)==1.25621

# 第59章
# 有理数精确推进，比较恢复带与限幅指标
def delay59(d,g10,cap=False):
    g=F(g10,10)
    x=[F(1)]
    for k in range(80):
        y=x[k]-g*x[max(0,k-d)]
        x.append(min(1,max(-1,y)) if cap else y)
    outside=[a for a in x if abs(a)>F(1,20)]
    inside=[abs(a)<=F(1,20) for a in x]
    first=next((i for i,v in enumerate(inside) if v),None)
    if cap:
        return first,sum(abs(v)==1 for v in x[1:])
    sustained=next((i for i in range(77) if all(inside[i:i+5])),None)
    last=next((i for i in range(77) if all(inside[i:])),None)
    assert sustained==last
    return round(float(max(map(abs,x))),3),round(-float(min(x))-.05,3),first,last,sum(a*b<0 for a,b in zip(outside,outside[1:]))
for param59,row59 in [((0,11),(1,.05,2,2,1)),((1,11),(43.436,43.386,None,None,28)),((1,7),(1,.560,8,17,5)),((2,7),(17.396,14.866,None,None,17)),((2,4),(1,.470,14,24,4)),((4,4),(6.272,6.222,None,None,9))]:
    assert delay59(*param59)==row59,delay59(*param59)
assert delay59(1,11,True)==(21,29) and delay59(2,7,True)==(6,24)
assert round(acos(-.5)/sqrt(3),3)==1.209
for d59 in range(6):
    z59=complex(cos(pi/(2*d59+1)),sin(pi/(2*d59+1)))
    close(abs(z59**d59*(z59-1)+2*sin(pi/(4*d59+2))),0)
    assert ((z59-1)/((d59+1)*z59-d59)).real>0

# 第60章
# 五态预测及各证据下的决策
P60=[[.65,.18,.02,.10,.05],[.10,.65,.10,.1,.05],[.1,.15,.45,.2,.1],[.1,.35,.25,.2,.1],[.1,.1,.15,.3,.35]]
assert all(isclose(sum(row),1) for row in P60)
prior60=[mean(col) for col in zip(*P60)]
for evidence60,norm60,risk60 in [([.05,.7,.05,.15,.05],.2539,[.824,2.750]),([.05,.1,.55,.2,.1],.1948,[4.413,1.599])]:
    raw60=[p*z for p,z in zip(prior60,evidence60)]
    close(sum(raw60),norm60)
    assert [round(sum(p*z for p,z in zip(raw60,loss))/norm60,3) for loss in [[1,0,6,4,5],[2,3,1,2,2]]]==risk60
assert 9<(-1/log(.9))<10 and round(1/log(2),2)==1.44
for v60 in (-1,1):
    close(mean([v60]*3+[-v60]),v60*.5)
    k60=v60/sqrt(3)
    close(-4*k60+4*k60**3,-8*k60/3)
    close(-4+12*k60**2,0)

# 第61章
from collections import deque
z61=[.15,.30,.91,.65,.90,.92,.95]
for base61,data61,val61 in [(1,z61,2.22),(.90,z61,1.60),(1,[.8,.85]+z61[2:],1.02),(1,z61[:-1],2.17)]:
    close(sum(max(0,base61-z) for z in data61),val61)
assert [j for j in range(5) if min(z61[j:j+3])>=.9]==[4]
assert [sum(c[:4]) for c in [[4,3,5,2,2,2,2],[2,1,3,2,1,1,1]]]==[14,8]
assert sum([4,3,5,2,2,2,2])==20
def windows61(arrivals):
    q=deque()
    for i,t in enumerate(arrivals):
        while q and arrivals[q[-1]]<=t:q.pop()
        q.append(i)
        while q[0]<=i-3:q.popleft()
        if i>=2:yield arrivals[q[0]]
assert list(windows61([10,5,6,7]))==[10,7]
for delays61 in product((0,3),repeat=6):
    a61=[t+d for t,d in enumerate(delays61)]
    assert list(windows61(a61))==[max(a61[i:i+3]) for i in range(4)]
for r61 in (F(i,100) for i in range(1,100)):
    assert (1+r61)/(r61-r61**3)>=4
assert (4+3)/(4+3+1)==.875

# 第62章
def hold62(x):
    r=[1/(1+exp(-a)) for a in x]
    p=[a*b for a,b in zip(r,r[1:])]
    w=[max(range(i+1),key=p.__getitem__) for i in range(len(p))]
    return sum(1-p[i] for i in w),[-(1-a)*sum(p[i] for i in w if i<=k<i+2) for k,a in enumerate(r)]
x62=[log(r/(1-r)) for r in [.9,.2,.9,.9,.3]]
close(hold62(x62)[0],2.02)
# 避开并列最大值
x62[0]+=.1
for i62,g62 in enumerate(hold62(x62)[1]):
    def shift62(h):return hold62([v+h*(k==i62) for k,v in enumerate(x62)])[0]
    close(g62,(shift62(1e-5)-shift62(-1e-5))/2e-5)
for both62,loss62 in [(True,1.95),(False,.90)]:
    q62=[4,2,6]
    vals62=[]
    for b62 in (3,3,2,1,3,3,3,3):
        todo62=deque(i for i,z in enumerate(q62) if z)
        for _ in range(b62):
            if not todo62:break
            k62=todo62.popleft()
            q62[k62]-=1
            if q62[k62] and both62:todo62.append(k62)
            if not both62:
                q62[k62]=max(q62[k62]-b62+1,0)
                break
        vals62.append(.25 if q62[0] else .65 if q62[1] else .9)
    close(sum(.9-v for v in vals62),loss62)
blocks62=[68-53-48+40,-3,5,-1]
assert mean(blocks62)==2 and round(sqrt(sum((x-2)**2 for x in blocks62)/12),2)==2.38

# 第63章
assert 72+4+4+2==100-12-6 and 5+3*2+2*3==17
assert (10+9,10+comb(10,2),comb(10,3))==(19,55,120)
assert 24+10+6+4+5<=50<16*3+10
assert [max(w for w in range(6) if 5+2*w+comb(w,2)<=cap) for cap in (10,9)]==[2,1]
o63=F(9,10)/F(1,10)
assert o63**2/(1+o63**2)==F(81,82)
assert 3+12*F(7,12)==10
assert [16-4-.75*c for c in [8,20]]==[6,-3]
def calls63(k):
    return 1 if k<2 else 1+calls63(k-1)+calls63(k-2)
assert list(map(calls63,range(6)))==[1,1,3,5,9,15]

# 第64章
from random import Random
rng64=Random(48)
def plan64(jobs,cap):
    d={(0,0,0):(0,0)}
    for k,(cost,value,must) in enumerate(jobs):
        e={} if must else dict(d)
        for key,(v,mask) in d.items():
            t=tuple(a+b for a,b in zip(cost,key))
            if all(a<=b for a,b in zip(t,cap)) and (t not in e or v+value>e[t][0]):
                e[t]=(v+value,mask|(1<<k))
        d=e
    return max(d.values(),default=None)
def replay64(jobs,cap,mask):
    left=list(cap)
    score=0
    for k,(cost,value,must) in enumerate(jobs):
        if mask>>k&1:
            for j,a in enumerate(cost):left[j]-=a
            score+=value
        elif must:return
    if min(left)>=0:return score
assert plan64([((1,1,1),0,1),((4,4,4),10,0),((2,3,1),6,0),((2,1,3),6,0)],(5,)*3)==(12,13)
for _ in range(500):
    j64=[(tuple(rng64.randrange(4) for _ in range(3)),rng64.randrange(-3,9),rng64.random()<.2) for _ in range(rng64.randrange(9))]
    cap64=tuple(rng64.randrange(8) for _ in range(3))
    sel64=plan64(j64,cap64)
    best64=max((a for a in (replay64(j64,cap64,m) for m in range(1<<len(j64))) if a is not None),default=None)
    if sel64 is None:assert best64 is None
    else:assert best64==sel64[0]==replay64(j64,cap64,sel64[1])
assert round(1+sum(a*log2(a) for a in [.1,.9]),3)==.531
close(5-(.6+.4*5),2.4)
assert (9+50)/19>2>(9+5)/10
assert 501**3==125751501 and .5*(1-.5)*(4-6)==-.5

# 第65章
assert max(8*x+7*y+4*z for x,y,z in product(range(2),repeat=3) if 3*x+3*y+2*x*y+2*z<=7)==12
assert ceil(log(.05)/log(.995))==598 and round(.995**100,3)==.606
assert isclose(3*.8*1.5*.9,3.24) and 7+3*6==19+6
for seq65 in product([-.2,0,.3],repeat=5):
    d65=0
    for k65,x65 in enumerate(seq65,1):
        d65=max(0,d65+x65-.1)
        close(d65,max(sum(v-.1 for v in seq65[j:k65]) for j in range(k65+1)))
# 构造恰有五十段错误的总体，独立检查样本比例的方差
ps65=[F(comb(50,k)*comb(150,40-k),comb(200,40)) for k in range(41)]
assert sum(ps65)==1 and sum(p*k for k,p in enumerate(ps65))==10
assert sum(p*(F(k,40)-F(1,4))**2 for k,p in enumerate(ps65))==F(160,199)*F(3,16)/40
assert round(.2*sqrt(.8*.25*.75/39),4)==.0124
assert 59+5+3*4<80==59+5+4*4

# 第66章
assert ceil(log(.05)/log(.99))==299
assert [round(1-.99**m,3) for m in [10,100]]==[.096,.634]
assert round(-log(.9)/.1,2)==1.05 and 6+.75*8+3+.5*10==2*10
assert 4+8+12+10+6+4==44<120-5-60-10==45
assert round(sum(3*.8**j-.5 for j in range(1,7))-12,2)==-6.15
close(.95*(1-.1**2),.9405)
def scan66(points,intervals):
    k=0
    for t in points:
        while k<len(intervals) and intervals[k][1]<=t:k+=1
        yield k if k<len(intervals) and intervals[k][0]<=t else None
points66=range(-1,13)
for intervals66 in [[],[(0,4),(4,7),(9,12)],[(1,2)],[(3,6),(7,8)]]:
    assert list(scan66(points66,intervals66))==[next((i for i,(a,b) in enumerate(intervals66) if a<=t<b),None) for t in points66]

# 第67章
for replace67 in [True,False]:
    pairs67=[(x,y) for x,y in product(range(4),repeat=2) if (replace67 or x!=y) and x//2==y//2]
    assert sum((x==3)!=(y==3) for x,y in pairs67)/len(pairs67)==(.25 if replace67 else .5)
assert round(.1**2*.5/(.1**2+.9**2),4)==.0061
assert [max(6,6+2+u,2+5,4) for u in (0,1)]==[8,9]
for d67,final67 in [(.01,.07),(.07,.49)]:
    e67=0
    for _ in range(3):e67=2*e67+d67
    close(e67,final67)
for x67 in (i/10 for i in range(121)):
    assert (1.5<=x67<=3.5 or 7.5<=x67<=10.5)==(min(x67-1,11-x67,max(4-x67,x67-7))>=.5)
close(6/(1-.85),40)
assert 9*4-(18+4*4)==2 and 1-8*.5*.5==-1

# 第68章
close(.98*.95*.9*.9,.75411)
assert ceil(1000*sqrt(.85/(.98*.95)))==956 and ceil(1000*.85/(.98*.95*.98))==932
close(70+1.01*(152-102),120.5)
assert [8*m-19 for m in range(1,5)]==[-11,-3,5,13]
assert max(6,6)+2<=10<6+6+2
def verify68(xs,ys):
    table={row[0]:(row,i) for i,row in enumerate(xs)}
    assert len(table)==len(xs)
    old=(-inf,-1)
    for row in ys:
        if row[0] not in table:return False
        expected,k=table.pop(row[0])
        if row!=expected or (row[1],k)<=old:return False
        old=(row[1],k)
    return not table
rows68=[("甲",5),("乙",1),("丙",1)]
for y68 in product(rows68,repeat=3):
    assert verify68(rows68,y68)==(list(y68)==sorted(rows68,key=lambda z:z[1]))
assert not verify68(rows68,[])

# 第69章
close(.8*(.98-.95)+.2*(.9-.4),.124)
close(.8+.1*(0-.8),.72)
assert [comb(12,2),3*comb(4,2)+comb(3,2),4*comb(3,2)+comb(4,2)]==[66,21,18]
for n69 in range(2,500):
    s69=ceil(n69**(1/3))
    g69,r69=divmod(n69,s69)
    assert g69*comb(s69,2)+comb(r69,2)<=n69*(s69-1)/2
def sources69(graph,origin,root):
    seen=set()
    todo=[root]
    while todo:
        p=todo.pop()
        if p not in seen:
            seen.add(p)
            todo.extend(graph.get(p,[]))
    return origin&seen
for records69 in [set(),{"现场"}]:
    for name69 in "甲乙":
        assert sources69({"甲":["乙"]+list(records69),"乙":["甲"]},records69,name69)==records69
e69=[12,37,18,38,43,40,28,19,13,11]
assert next(k for k in range(3,11) if min(e69[k-3:k])>35)==6
assert next(k for k in range(8,11) if max(e69[k-2:k])<15)==10
assert round((.5+9/98)*50,1)==29.6

# 第70章
from itertools import permutations
from functools import lru_cache
from random import Random
def graph70(nodes):
    v=set(nodes)
    def load(d):
        return sum(nodes[i][1] for i in d if any(i in nodes[j][0] for j in v-d))
    @lru_cache(None)
    def dp(d):
        if not d:return 0
        return min(max(dp(d-{i}),load(d-{i})+sum(nodes[i][1:])) for i in d
                   if nodes[i][0]<=d-{i} and not any(i in nodes[j][0] for j in d))
    def direct(order):
        peak=0
        live={}
        for i in order:
            a,b,c=nodes[i]
            if not a<=set(live):return inf
            peak=max(peak,sum(live.values())+b+c)
            live[i]=b
            for x in list(live):
                if not any(x in nodes[y][0] for y in order[order.index(i)+1:]):del live[x]
        return peak
    assert dp(frozenset(v))==min(map(direct,permutations(nodes)))
    return direct
d70=graph70({i:(set(a),b,c) for i,a,b,c in zip("SHPRTBF",["","","","S","HR","PR","TB"],[2,1,2,2,1,1,1],[1,0,0,2,1,0,1])})
assert [d70(x) for x in ["SHPRTBF","SRHTPBF"]]==[9,6]
rng70=Random(70)
for n70 in range(1,7):
    for _ in range(18):
        rows70=[(i,({j for j in range(i) if rng70.randrange(2)},rng70.randrange(4),rng70.randrange(3))) for i in range(n70)]
        rng70.shuffle(rows70)
        graph70(dict(rows70))
assert sum(4**i for i in range(7))==5461
close(.8*.5+.1,.5)
assert .8*6+5<10<.8*7+5
assert .5*5+2<=5<.5*5+3==5.5

# 第71章
assert sum(3**d for d in range(21))==5230176601
assert 3**20*32==111577100832
assert round(2**40/1e6/86400,1)==12.7
assert F(46,50)==F(92,100)
assert [2*(1+lost)+ride+1 for lost in (0,1) for ride in (3,4)]==[6,7,8,9]
close(1-.1*.3,.97)
# 两个状态、二值读数，对读数各选一项动作。分别枚举真阳性率和假阳性率。
for p71,q71 in product([F(i,10) for i in range(11)],repeat=2):
    best71=max(p71*a+(1-p71)*b+q71*(1-a)+(1-q71)*(1-b)
               for a,b in product((0,1),repeat=2))
    assert best71==1+abs(p71-q71)

# 第72章
close(1-sum(comb(10,j)*.1**j*.9**(10-j) for j in range(3)),.0701908264)
assert (84+6*6,84+28+40,84+40+20*10)==(120,152,324)
close(.1*.9/(.1*.9+.9*.1),.5)
for m72 in range(1,20):
    assert sum(j==m72+1-j for j in range(1,m72+1))==m72%2
# 反向闭包；动作响应组为空，或仅有自环时，不能靠自身证明可达。
def solve72(graph):
    rank={0:0}
    while True:
        nxt={v:1+min(max(rank[w] for w in a) for a in groups if a and a<=rank.keys())
             for v,groups in graph.items() if v not in rank and any(a and a<=rank.keys() for a in groups)}
        if not nxt:return rank
        rank.update(nxt)
assert solve72({1:[{0,1}],2:[set()],3:[{2},{0}],4:[{0,3}]})=={0:0,3:1,4:2}

# 第73章
assert [sum([1,2,4,4,4,1][k:k+3]) for k in range(4)]==[7,10,12,9]
assert (100//10,(100-10)//6,(100-52)//6)==(10,15,8)
for paired73,x73 in [(0,2),(1,F(7,3))]:
    def u73(x):
        y=7-2*x
        return 6*log(1+x)+4*log(1+y)+paired73*min(x,y)
    assert max(range(211),key=lambda i:u73(F(i,60)))==x73*60
def score73(t):
    return 5.15*(1-exp(-.52*t))*exp(-.035*t*t)-.09*t
left73,right73=0,5
for _ in range(60):
    t73=(left73+right73)/2
    if 5.15*exp(-.035*t73*t73)*(.52*exp(-.52*t73)-.07*t73*(1-exp(-.52*t73)))>.09:left73=t73
    else:right73=t73
assert (round(t73,4),round(score73(t73),4))==(2.4523,2.7861)
assert max(range(11),key=score73)==2
assert [max((g for c,g in [(2,7),(3,7+F(3,4)*2-F(1,4)*2),(3,5)] if c<=b),default=None) for b in [1,2,3]]==[None,7,8]
close(exp(.5-.3)*exp(.5-1.3),exp(-.6))

# 第74章
def radial74(r,t):
    return 1.5/sqrt(1+((1.5/r)**2-1)*exp(-5*t))
for r74 in (.75,1.5,2.1):
    for t74 in (0,.2,1):
        value74=radial74(r74,t74)
        close((radial74(r74,t74+1e-6)-radial74(r74,t74-1e-6))/2e-6,5/4.5*(2.25-value74**2)*value74)
assert sum((1,2,2,2,1))==8
def success74(b,p):
    return sum((p**sum(a))*((1-p)**(2-sum(a))) for a in product((0,1),repeat=2) if b>=4+2*sum(a))
assert [success74(b,F(1,10)) for b in (4,6,8)]==[F(81,100),F(99,100),1]
assert round(.99**100,3)==.366
assert .5**4==1/16 and (1-F(9,10))**2==F(1,100)
assert .5<.6<e-2
ts74=[2*pi*i/120 for i in range(120)]
hs74=[(sin(t)-cos(t))/2 for t in ts74]
close(mean(h*h for h in hs74),.25)
close(mean(h*sin(t) for h,t in zip(hs74,ts74)),.25)

# 第75章
assert round(-.5*(log(.8)+log(.3)),3)==.714
for c75 in [1,1.5,2]:
    a75,b75=2*c75-3,-1-c75
    assert (3*a75+b75,-2*a75+b75)==(-10+5*c75,5-5*c75)
close(mean(max(0,.8-x) for x in (.9,.6,.8,.1))+.1*mean([0,2,0,5]),.4)
close(2*.1*.5,.1)
close(.1**2/.02,.5)
close(2*.1*.2,.04)
# 两拍各一路输入，经同一方向 (1,2) 进入工作区。格拉姆矩阵为 [[2,4],[4,8]]。
def response75(a,b):
    return a+b,2*(a+b)
def gram75(v,w):
    return 2*v+4*w,4*v+8*w
assert gram75(-2,1)==(0,0)
for r75 in range(-10,11):
    # 同时移动 (r,2r) 的最低费输入在两拍等分，对应 a=(r/2,0)。
    half75=F(r75,2)
    target75=gram75(half75,0)
    assert response75(half75,half75)==target75==(r75,2*r75)
    for k75 in range(-4,5):
        assert response75(half75+k75,half75-k75)==target75
        assert (half75+k75)**2+(half75-k75)**2==2*half75**2+2*k75**2
# 对 3 项请求与 3 条回执的全部 512 种相容关系，保序递推与成对枚举对照。
def pairs75(matrix):
    ids=range(3)
    d=[[0]*4 for _ in range(4)]
    for i,j in product(ids,repeat=2):
        d[i+1][j+1]=max(d[i+1][j],d[i][j+1],d[i][j]+matrix[3*i+j])
    for k in range(3,-1,-1):
        if any(all(matrix[3*i+j] for i,j in zip(rows,cols))
               for rows in combinations(ids,k) for cols in combinations(ids,k)):
            assert d[3][3]==k
            break
for matrix75 in product((0,1),repeat=9):pairs75(matrix75)
assert {int(5>end) for end in (4,6)}=={0,1}
def score75(row,c):
    return sum(a*b for a,b in zip(row,[.3,.2,.2,c,.2]))
x75,y75=(.1,.2,.8,.25,.6),(.2,.25,.15,.45,.1)
close(score75(x75,.1),.375)
close(score75(y75,.1),.205)
close(score75(x75,.95),score75(y75,.95))

# 第76章
v76=.9
d76=12*(v76**12-1)*v76**11
close(3*(v76**12-1)*v76**2*v76**9,d76/4)
assert (round(d76,2),round(d76/4,2))==(-2.7,-.68)
# 按拍核准后再提交重置或重建，返回已付金额、待重建步数、是否及时履约。
def audit76(mode,n,budget,deadline):
    spent=rem=0
    for t in range(1,n+1):
        cost,new=1,rem
        if mode==0:cost+=1
        if mode==2:
            if t%4==0:cost,new=3,2
            elif rem:cost,new=2,rem-1
        if spent+cost>budget:return spent,rem,False
        spent+=cost
        rem=new
    if mode==1:rem=2
    delay=1+rem
    if spent+delay>budget:return budget,max(0,rem+spent-budget),False
    return spent+delay,0,delay<=deadline
assert audit76(2,4,5,3)==(3,0,False)
assert audit76(2,5,7,3)==(6,2,False)
for n76 in range(4,61):
    m76,p76=divmod(n76,4)
    for t76 in (1,2,3):
        assert audit76(2,n76,1000,t76)==(n76+4*m76+1,0,t76>=1+max(0,2-p76))
for mode76,row76 in enumerate([[4,4,8,8],[0,8,0,8],[2,4,4,8]]):
    assert row76==[sum(audit76(mode76,m+p,b,t)[2] for m,p in product([4,12],range(4)))
                   for b,t in product([24,40],[1,3])]
a76=.35/2
close(((1-a76*a76)/(1+a76*a76))**2+(2*a76/(1+a76*a76))**2,1)
assert round(2*atan(a76),4)==.3465
assert round(degrees((.35-2*atan(a76))*100))==20
assert 14*15==30+12*15 and 14*20>30+12*20
assert ceil(log(.05)/log(.99))==299
close(.9*8+.1*40,11.2)
def quarter76(x,y,rate):
    return -sqrt(rate)*y,x/sqrt(rate)
xy76=(0,1)
for i76 in range(10):
    xy76=quarter76(*quarter76(*xy76,2),1)
    close(hypot(*xy76),2**((i76+1)/2))
