#!/usr/bin/env python3
"""第159至188章与附录Q至Y的数值和边界复验。"""
import math, statistics, itertools
from fractions import Fraction as F
from math import isclose, exp, log, sqrt

# 159 对称耦合的两种初态；有限队列逐层回推
def coupled(x,y):
    for _ in range(10):
        x,y=.6*x+.55*y,.55*x+.6*y
    return x,y
assert round(coupled(1,1)[0],2)==4.05 and abs(coupled(1,-1)[0])<1e-12
assert .6**2<4*1.1 and sqrt(1.1)>1
def recover(q):
    return {x for x in range(9) if any(all(max(0,x+a-u) in q for a in range(4)) for u in range(6))}
q={0,1,2}
for bound in [4,6,8]:
    q|=recover(q)
    assert q==set(range(bound+1))


# 160 两张清单、平方损失、干预界与信息量
def rankeff(p):
    return exp(-sum(x*log(x) for x in p if x))
assert rankeff([.5,.5])==2 and isclose(rankeff([.5]+[.1]*5),sqrt(20))
for p,e in [(.8,.4),(.4,.24)]:
    assert isclose(.4*(1-p)**2+.6*p**2,e)
possible=[(30+i+j,i==10) for i in range(11) for j in range(31)]
for mono,low in [(False,30),(True,40)]:
    y=[n for n,ok in possible if ok or not mono]
    assert (min(y),max(y))==(low,70)
assert .9 < -sum(x*math.log2(x) for x in (.49,.51)) <1


# 161 脉冲极限、风险增量、九格汇聚及休息效果
x=0
for peak in [.4,.5,.525]:
    x=x/4+.4
    assert isclose(x,peak)
assert F(2,5)/(1-F(1,4))==F(8,15)
for x,inc in [(.10,.0704),(.95,.0024)]:
    assert isclose((1-x)**2-(1-x-.04)**2,inc)
w=[0,3,1,1,2,1,0,2,0]
assert sum(w)==10 and sum(i*j for i,j in zip(w,[2,8,4,6,4,2,8,2,0]))==48
assert isclose(.2+.6/4,.35) and round(.45+.35/4,2)==.54


# 162 固定势值的熵导数，深度收益和首个临界增益
def entropy_162(t):
    a=[exp(-v/t) for v in range(3)]
    p=[x/sum(a) for x in a]
    return -sum(x*log(x) for x in p),p[1]+4*p[2]-(p[1]+2*p[2])**2
for t in [.4,.8,1,2]:
    h=1e-6
    assert isclose((entropy_162(t+h)[0]-entropy_162(t-h)[0])/(2*h),entropy_162(t)[1]/t**3,rel_tol=1e-7)
assert math.ceil(100/log(4))==73
assert [u-20-2*sum(3**j for j in range(d+1)) for d,u in enumerate([0,40,52,150,300])]==[-22,12,6,50,38]
lo,hi=2.44,2.45
for _ in range(40):
    w=(lo+hi)/2
    if .8*w+math.atan(w)<math.pi:lo=w
    else:hi=w
assert abs(.8*w+math.atan(w)-math.pi)<1e-11 and 2.644<math.hypot(w,1)<2.645

# 163 对比常数步推进和逐拍扫描，覆盖同拍发出与重叠
def finish_163(t,e,p,b,c):
    s=max(t,e)
    s+=max(0,b-s%p)
    r=p-s%p
    return s+c+b*((max(0,c-r)+p-b-1)//(p-b))
count=0
for p in range(2,7):
    for b,c,starts in itertools.product(range(p),[1,3,8],itertools.combinations_with_replacement(range(11),3)):
        x=y=0
        for t in starts:
            x=finish_163(t,x,p,b,c)
            y=max(y,t)
            left=c
            while left:
                left-=int(y%p>=b)
                y+=1
            assert x==y
        count+=1
assert count==17160
assert [finish_163(t,0,10,4,3)-t for t in range(10)]==[7,6,5,4,3,3,3,3,7,7]
assert [i for i in range(9) if all(max(0,i-3)+w<=2 for w in range(3))]==[0,1,2,3]

r={0,1,2}
for j in range(1,4):
    r|={x for x in range(9) if all(max(0,x-3)+w in r for w in range(3))}
    assert max(r)==2+j

# 164 逐前缀复算监督恢复、现行许可和变差账本
assert [round(.2*(1-p)+.7*p,2) for p in [.8,.4]]==[.6,.4]
for ops in itertools.product("+-RAY",repeat=5):
    history=[0]
    credit=0
    permit=True
    for op in ops:
        before=permit
        if op in "+-" and permit and credit<4:
            history.append(history[-1]+(1 if op=="+" else -1))
            credit+=1
            assert credit<=4
        if op=="R":
            credit+=abs(history[-1])
            history.append(0)
        if op in "AY":permit=op=="A"
        if op=="R":assert permit==before
        assert credit==sum(abs(y-x) for x,y in zip(history,history[1:]))
assert [sum(t-10<i<=t for i in range(4)) for t in [9,10]]==[4,3]


# 165 穷举 70 种卡序；按班末获得反馈
scores={}
for chosen in itertools.combinations(range(8),4):
    contrast=good=0
    for start in range(0,8,2):
        n=sum(t in chosen for t in (start,start+1))
        good+=2 if contrast>=2 else n
        contrast+=n==1
    k=(good,4 if contrast>=2 else 2)
    scores[k]=scores.get(k,0)+1
assert scores=={(4,2):6,(4,4):32,(6,4):32}
for n,p in [(2,.3483),(3,.0837)]:
    assert isclose(sum(math.comb(4,i)*.3**i*.7**(4-i) for i in range(n,5)),p)
assert (90-70)-(98-95)==17


# 166 三班均值与两窗进入；中断后清空历史
def transitions_166(series):
    history=[]
    prev=False
    opened=False
    states=[]
    for x in series:
        if x is None:
            history=[]
            prev=opened=False
        else:
            if not 0<=x<=100:raise ValueError(x)
            history.append(x)
            if len(history)>=3:
                score=sum(history[-3:])
                opened=(score>=180 if opened else prev and score>240)
                prev=score>240
        states.append(opened)
    return states
for xs in itertools.product([59,60,61,79,80,81], repeat=5):
    a,b,c=(sum(xs[j:j+3]) for j in range(3))
    assert transitions_166(xs)[-2:]==[a>240 and b>240,(a>240 and b>240 and c>=180) or (b>240 and c>240)]
s=transitions_166([84,84,72,90,84,66,50,64,60,95,95,95,95,None,None,90])
assert [i+1 for i,x in enumerate(s) if x]==[5,6,7,8,12,13]
assert transitions_166([90]*4+[None]+[90]*4)[4:]==[False]*4+[True]
try:transitions_166([101])
except ValueError:pass
else:raise AssertionError('166 非法得分')
assert 2/(.1*.2)>99.99 and 4/.8==5

# 167 交互与可区分性、配对迟到、自治下限
y00,y10,y01,y11=1,4,3,10
assert y11-y10-y01+y00==4 and 4*2**2/16==1
assert 6+1<10-1 and 6+2==10-2
assert sum([0]*3+[1]*6+[-1]*2+[0]*9)/20==.2
assert .9*.8*.6944<.5<.9*.8*.6945
assert sum([3,2,-1,3,1])==10-2


# 168 条件处置、证据权重与两层预测
assert F(90,100)*F(81,90)*(F(72,81)+F(9,81)*F(6,9))==F(78,100)
w=[F(1,4)]*8+[1]
assert sum(w)**2/sum(x*x for x in w)==6
zeros=0
for i,j,k in itertools.product(range(11),repeat=3):
    den=i*j+(10-i)*k
    if den==0:zeros+=1
    else:assert F(i*j,den)+F((10-i)*k,den)==1
assert zeros==31 and F(4,9)*F(9,10)+F(5,9)*F(1,2)==F(61,90)

# 169 常驱动分段积分、编码与提案得分，交换顺序后的来源分组
def decay169(x,t):
    k=log(2)/2
    return exp(-k*t)*x-.1*math.expm1(-k*t)/k
assert isclose(decay169(1,2),decay169(decay169(1,1),1))
assert 180+6*12==252 and 180+6*70==600
assert [2*v+4*p-c-r for v,p,c,r in [(70,90,30,10),(90,40,70,20),(90,95,70,20)]]==[460,250,470]
for s in itertools.product(range(3),repeat=4):
    for order in itertools.permutations(range(4)):
        d={}
        for i in order:d.setdefault(s[i],set()).add(i)
        assert all((i in d[s[j]])==(s[i]==s[j]) for i in order for j in order)

# 170 对照四段二值链，分别枚举路径与递推边际
assert F(35,100)*(F(1,2)-F(1,10))==F(14,100)
assert round(1+sum(x*math.log2(x) for x in (.2,.8)),4)==.2781
def chain170(a,controls):
    rows=[(F(l,100),F(u,100)) if c is None else (c,c) for c,(l,u) in zip(controls,[(20,80),(10,90),(25,75),(20,80)])]
    marg=[a]
    for l,u in rows:marg.append(l+(u-l)*marg[-1])
    bypath=[0]*4
    for path in itertools.product((0,1),repeat=4):
        prob=1
        for prev,row,nextval in zip((a,)+path,rows,path):
            prob*=row[prev] if nextval else 1-row[prev]
        for i,v in enumerate(path):bypath[i]+=v*prob
    assert bypath==marg[1:]
    return marg[-1]
for interventions in itertools.product((None,0,1),repeat=4):
    assert chain170(1,interventions)-chain170(0,interventions)==(F(144,1000) if all(c is None for c in interventions) else 0)

# 171 恢复的端点判据与几何级数，含零留存、零服务
peak171=F(6)
for expected in ('8.24','9.6736','10.591104'):
    peak171=F(4,5)*(F(4,5)*peak171-2)+6
    assert peak171==F(expected)
for r,a,u,d in itertools.product(range(4),range(5),range(5),range(4)):
    k=F(a,5)
    xs=[]
    for i in range(11):
        x=i
        for _ in range(r):x=max(0,k*x-d)
        assert x==max(0,k**r*(i+d/(1-k))-d/(1-k))
        xs.append(k*x+u)
    assert xs==sorted(xs) and (xs[-1]<=10)==all(x<=10 for x in xs)
assert F(4,5)*F(28,10)+6==F('8.24')

# 172 即时与跨班状态，档案分布偏差，两个注意耦合模态
x,m=1,0
for j in range(1,21):
    x,m=.2*x,.95*m+.1*x
    assert isclose(m,.1*(.95**j-.2**j)/.75)
    if j==5:assert round(m,4)==.1031
assert round(m,4)==.0478
assert round(.4*log(4)+.6*log(2/3),4)==.3112
assert [round(log(10)/v,1) for v in [.01,1.99]]==[230.3,1.2]
assert (60-10)-(80-50)==20

# 173 一拍延迟和同步三环，成对扰动的有限差分
x=y=F(1)
for _ in range(8):x,y=x-F(6,5)*y,x
assert x==F('-2.552')
def response173(i,v):
    x,y,z=[v*int(i==j) for j in range(3)]
    hist=[]
    for _ in range(64):
        x,y,z=(6*x+z)/8,(x+15*y)/16,(y+63*z)/64
        hist.append((x,y,z))
    return hist
mat173=[]
for i in range(3):
    plus,minus=response173(i,F(1,2)),response173(i,F(-1,2))
    mat173.append([[x-y for x,y in zip(p,m)] for p,m in zip(plus,minus)])
assert max((mat173[2][t][0],t+1) for t in range(16))[1]==11
assert [round(float(mat173[2][j-1][0]),6) for j in [11,16,64]]==[.428165,.416316,.280818]
assert mat173[0][1][2]==F(1,1024)
assert max(sum(col[2][i] for col in mat173) for i in range(3))<1
assert round(1-.05**(1/20),3)==.139

# 174 复牛顿法在首次虚根两侧跟踪同一分支，核对增益和分箱
import cmath
for k in (1,2,3):
    dc=math.pi/(2*k)
    def root174(d):
        s=k*1j
        for _ in range(8):
            v=k*cmath.exp(-s*d)
            s-=(s+v)/(1-d*v)
        assert abs(s+k*cmath.exp(-s*d))<1e-10
        return s.real
    assert isclose((root174(dc+1e-6)-root174(dc-1e-6))/2e-6,k*k/(1+(k*dc)**2),rel_tol=1e-7)
assert F(abs(48-54)+abs(30-24),100)==F(12,100) and 48+30==54+24
assert F(9,10)**7<=F(1,2)<F(9,10)**6
assert round(1.1**10,2)==2.59 and round(.85**10,3)==.197

# 175 等累计压力下的时序、回算、基线和耦合谱
e175=exp(-1)
assert [round(x,3) for x in ((1-e175)*e175,1-e175,(1-e175**2)/2)]==[.233,.632,.432]
for eta in (F(1,4),F(1,2),F(1)):
    v=0
    for n in range(1,21):
        v=(1-eta)*(v+F(1,2))
        assert v==F(1,2)*(1-eta)*(1-(1-eta)**n)/eta
assert round(.8-.6*.9**10,3)==.591
assert isclose(1-sqrt(1.05*(.81/1.05)),.1)

# 176 延迟负荷包络与请求后等待。对照末拍先收回执和先查截止
x=y=F(0)
for j in range(1,101):
    x,y=x+F(8,100)-F(54,100)*y,x
    if j==3:assert x==F('0.1968')
    if j>=4:assert x<F('.192')
assert math.hypot(-4/27,(.08-2/27)/sqrt(.29))<.15
def wait176(h,k,early):
    sent=accepted=False
    for j in range(h):
        if not sent:sent=True;continue
        if early and j==h-1:return False
        if j==k:accepted=True
        if accepted:return True
    return False
entries176=[(h,k) for h in range(2,19) for k in list(range(1,23))+[None]]
passed176={a for a in entries176 if wait176(*a,False)}
assert len(passed176)==153 and len(entries176)-len(passed176)==238
assert passed176.symmetric_difference(a for a in entries176 if wait176(*a,True))=={(h,h-1) for h in range(2,19)}

# 177 写入的后验、归一化小样本与重新开放反证的机会
s1,s0,p=F(4,5),F(1,20),F(1,5)
q=s1*p/(s1*p+s0*(1-p))
assert q==F(4,5) and q/s1/(q/s1+(1-q)/s0)==p
assert sum(F(1,1+2*i) for i in range(2))/2==F(2,3)
assert 13<log(4)/.1<14
assert .98**149<.05<=.98**148
assert F(12,100)/(1-F(9,10)+F(1,10))==F(3,5)

# 178 重复消费同一证据、角色图和有限留样偏差
p=.9
for m in range(1,51):
    p*=.98
    assert isclose(p,.9*.98**m)
assert round(p,3)==.328 and round(1-.98**50,3)==.636
assert round(-1/log(.98),1)==49.5
assert isclose(.3/math.hypot(.3,.4),.6)
assert [round(sqrt(.9*.8)/(x+.01),2) for x in (.3,.02)]==[2.74,28.28]
q=48/58
assert round(q*log(2*q)+(1-q)*log(2*(1-q)),4)==.2335

# 179 四窗练习的样本空间、条件选择的信息量和慢偏置积累
for p in [.5,.9,.98]:
    successful, familiar, info = 0,0,0
    for s in itertools.product((0,1),repeat=3):
        f=sum(s)
        prob=p**f*(1-p)**(3-f)
        familiar+=prob*(f+int(f<3))
        successful+=prob*(f<3 or int(f<3)==0)
        info+=prob*(f/p-(3-f)/(1-p))**2
    assert isclose(successful,1) and isclose(info,3/p/(1-p))
    assert isclose(familiar,3*p+1-p**3)
    if p==.9: assert isclose(familiar,2.971)
    paths=list(itertools.product((0,1),repeat=4))
    def prob4(s): return p**sum(s)*(1-p)**(4-sum(s))
    assert isclose(sum(prob4(s)*.3**s.count(0) for s in paths),(1-.7*(1-p))**4)
    assert isclose(sum(prob4(s)*(sum(s)/p-s.count(0)/(1-p))**2 for s in paths),4/p/(1-p))
for w in (0,1):
    natural=(w,w)
    flipped=(w,1-w)
    policies=(lambda w,o:w,lambda w,o:o)
    assert len({f(*natural) for f in policies})==1
    assert len({f(*flipped) for f in policies})==2
r=exp(-1/100)
z=0
for n in range(1,101):
    z=z*r+1-r
    assert isclose(z,1-r**n) and z<1

# 180 延迟稳定边界、交替切换、记忆加权、检查点恢复
xs=[1,1]
for _ in range(6): xs.append(xs[-1]-xs[-2])
assert xs[2:]==[0,-1,-1,0,1,1]
A=((.5,1),(0,.5))
B=((.5,0),(1,.5))
(a,b),(c,d)=[[sum(i*j for i,j in zip(row,col)) for col in zip(*A)] for row in B]
assert a+d==1.5 and a*d-b*c==.0625
assert round(((a+d)+sqrt((a-d)**2+4*b*c))/2,4)==1.4571
assert round(-1+sqrt(1.2),4)==.0954 and round(-1+sqrt(.6),4)==-.2254
assert round((.9/.4)**4,2)==25.63
assert [(4*F(i,12)+1)/7 for i in (1,3)]==[F(4,21),F(2,7)]
events=list(enumerate([('发','31'),('回','31'),('发','停'),('回','停'),('诺','曲线'),('结','旧')],41))
def replay180(start,events,strict=True):
    i,done,q=map(set,start[:3])
    seq=start[3]
    for j,(action,k) in events:
        if strict and seq+1!=j: raise ValueError('缺号')
        if action=='发': i.add(k)
        if action=='回':
            assert k in i
            done.add(k)
        if action=='诺': q.add(k)
        if action=='结': q.remove(k)
        assert done<=i
        seq=j
    return i,done,q,seq
init=(set(),set(),{'旧'},40)
end=replay180(init,events)
assert end==({'31','停'},{'31','停'},{'曲线'},46)
for m in range(7): assert replay180(replay180(init,events[:m]),events[m:])==end
gap=events[:4]+events[5:]
assert replay180(init,gap,False)[2]==set()
try: replay180(init,gap)
except ValueError: pass
else: raise AssertionError('未拦缺号')

# 181 逐秒损失、缺失观测和七维联合通过
q=[20,60,90,70,90,95,100,96,98]
idx=[i for i in range(len(q)-2) if min(q[i:i+3])>=90]
assert (q.index(90),idx[0],idx[0]+2)==(2,4,6)
assert sum(100-x for x in q[:-1])==179
assert sum(200-x-y for x,y in zip(q,q[1:]))==280
scores=[]
for missing in itertools.product((0,1),repeat=5):
    loss=sum((8-10*y)**2 for y in (1,1,1,1,0)+missing)
    assert loss==400-60*sum(missing)
    assert (loss<=200)==(sum(missing)>=4)
    scores.append(loss)
assert (min(scores),max(scores))==(100,400)
for n in range(1,101):
    assert 2*sum(n-i for i in range(1,n+1))==n*(n-1)
assert [sum(all(x!=y for y in failures) for x in range(10)) for failures in [range(7),[0]*7]]==[3,9]

# 182 三种义务能否压缩到两值、接班对照与迟滞
assert all(len(set(c))<3 for c in itertools.product([0,1],repeat=3))
assert 20*19==380 and 5*5==25
assert F(12)/(F(1,2)-F(2,10))==40
assert F(6-1,20)==F(1,4) and F(8-5-1+0,20)==F(1,10)
assert {len({d}|set(range(5))) for d in range(20)}=={5,6}
weight=52
status=False
for inc,expected,b in zip([10,12,-8,-4],[62,74,66,62],[False,True,True,True]):
    weight=min(100,max(0,weight+inc))
    status=weight>=70 or (status and weight>45)
    assert (weight,status)==(expected,b)

# 183 换尺、串联可用率、有限观测对增益的约束
diff=[x-y for x,y in [(210,170),(226,185),(218,179)]]
assert statistics.mean(diff)==40 and [i-40 for i in diff]==[0,1,-1]
bounds=set.intersection(*(set(range(i-2,i+3)) for i in [13,15,14]))
chain={a+b for a in bounds for b in range(-4,-1)}
assert chain==set(range(9,14)) and chain & set(range(12,15))=={12,13}
assert not chain & set(range(16,19))
tau=-10/log(.95)
assert round(tau)==195 and isclose(exp(-100/tau),.95**10)
# 7*2*41 组，最小偏差可达区间端点
for b in range(1,8):
    for y in [-8,8]:
        for k10 in range(41):
            gain=F(k10,10)
            assert all((y-e)*(y-e-gain*y)>=0 for e in range(-b,b+1))==(gain<=1-F(b,abs(y)))

# 184 按同一计量基础校验费用、时延和相关性
assert next(n for n in range(100) if 12*n>180+6*n)==31
assert sum((2,6,8,4,2,16))==38 and sum((2,1,2,3,2,16))==26
assert F(38,26)*F(6,9)==F(38,39)
assert 2+20*F(15,100)*F(10,100)<20*F(15,100)<2+20*F(10,100)
assert [F(10)/(1+9*r) for r in (0,1,F(1,3))]==[10,1,F(5,2)]
# 三层两候选，穷举两段共八条边是否允许，同时核对提案与审批分离
for allowed in itertools.product((False,True),repeat=8):
    def fee184(j,a,b):
        return (j+a+b)%3 if allowed[4*j+2*a+b] else math.inf
    cost=((1,2),(2,1),(1,math.inf))
    full=min(cost[0][a]+cost[1][i]+cost[2][b]+fee184(0,a,i)+fee184(1,i,b)
             for a,i,b in itertools.product(range(2),repeat=3) if a!=b)
    dp={(a,a):cost[0][a] for a in range(2)}
    for j in range(2):
        dp={(a,i):cost[j+1][i]+min(dp.get((a,k),math.inf)+fee184(j,k,i) for k in range(2))
            for a,i in itertools.product(range(2),repeat=2) if j==0 or a!=i}
    assert full==min(dp.values())
for order in itertools.permutations('甲乙'):
    version,accepted=17,[]
    for name in order:
        if version==17:
            version+=1
            accepted.append(name)
    assert accepted==[order[0]]
assert [sum(v) for v in ([1]*9+[8],[8]*10)]==[17,80]

# 185 全区间自守判据与三种沙盘实验
for L,d,c in itertools.product(range(11),range(7),range(7)):
    safe=all(any(all(0<=x+u+w<=L for w in range(-d,d+1))
                 for u in range(-c,c+1)) for x in range(L+1))
    assert safe==(L>=2*d and c>=d)
for r,s in [(0,F(1,4)),(F(1,8),F(1,6))]:
    paths=[((r if i else 1-r)*(s if j else 1-s),i^j) for i,j in itertools.product((0,1),repeat=2)]
    assert sum(p for p,wrong in paths if wrong)==F(1,4)
assert round(1+.25*math.log2(.25)+.75*math.log2(.75),3)==.189
assert F(9*6+2-9*2-6,10)==F(16,5)
for cap,target in [(10,F(9,10)),(6,F(8,9))]:
    rows=[[F(min(cap,2+6*m+w)) for w in (-1,1)] for m in (0,1)]
    assert statistics.pvariance(list(map(statistics.mean,rows)))/statistics.pvariance(sum(rows,[]))==target

# 186 探针、三次复测与快照次序
assert [len([s for s in itertools.combinations(range(1,9),3) if len(set(s)&{2,5,7})==j]) for j in range(4)]==[10,30,15,1]
assert [len(set(s)&{2,5,7}) for s in ((2,5,7),(1,4,7),(2,4,6),(3,6,8))]==[3,1,1,0]
for p,d in itertools.product((F(i,8) for i in range(9)),repeat=2):
    assert (2+8*p*(1-d)<8*p)==(8*p*d>2)
def first186(photo,direct):
    g=x=u=0
    seq=[]
    for t in range(5):
        a=g if direct else x
        seq.append((a,u))
        g,x,u=photo if t==0 else g,g,u+a
    return seq
for direct in (True,False):
    pairs=list(zip(first186(1,direct),first186(0,direct)))
    assert [next(t for t,(i,j) in enumerate(pairs) if i[c]!=j[c]) for c in (0,1)]==([1,2] if direct else [2,3])

# 187 预算、复测、时间口径及组成能力
for p in (F(i,80) for i in range(81)):
    without=min(4,8*p)
    after=(min(3,8*p)+min(5,8*p))/2
    assert without-after==max(0,min(8*p-3,5-8*p)/2)<=.5
assert 128/16==8 and 80/16==5 and (128+10,80+70)==(138,150)
assert (6*10,60+20*2)==(60,100)
traces=['111']*3+['011']*5+['010','000']
lost=[s for s in traces if s[0]=='0']
assert sum(s[-1]=='1' for s in traces)==8
assert len(lost)==7 and sum('1' in s for s in lost)==6
assert sum('1' in s and '10' not in s for s in lost)==5
for weights,ref in [((70,15,10,5),(75,95)),((70,5,5,20),(90,80))]:
    required=[set('门送验'+extra) for extra in ('','改','复','交')]
    assert tuple(sum(w for w,r in zip(weights,required) if r<=skills) for skills in
                 (set('门送验交'),set('门送验改复')))==ref

# 188 交互、结构流、局部资源和延迟试验。
assert (12-7)-(8-6)==3
assert (5-2+1-1,4+2-1,2+1-2+2)==(3,5,3)
assert 3+6+3==12
assert max(sum(a*b for a,b in zip(s,[90,68,64])) for s in itertools.product([0,1],repeat=3) if 4*s[0]+2*sum(s[1:])<=4)==132
for k,ends in [(F(3,4),(-131,559)),(1,(4096,4096)),(F(5,4),(16901,4031))]:
    r=[F(1),F(1)]
    def q188(b,a):
        return b*b-b*a+k*a*a
    for t in range(12):
        a,b=r[-2:]
        c=b-k*a
        r.append(c)
        assert q188(c,b)==k*q188(b,a)
        delta=F(1,16)
        M=max(map(abs,(a,b,c)))
        for u,v,w in itertools.product((-delta,delta,0),repeat=3):
            x,y,z=a+u,b+v,c+w
            diff=q188(z,y)-k*q188(y,x)
            assert diff==(z-k*x)*(z-y+k*x)
            assert abs(diff)<=(1+k)*(2+k)*(2*M*delta+delta**2)
            assert abs(z-y+k*x)<=(2+k)*delta
    assert tuple(x*4096 for x in r[-2:])==ends
assert r[2:7]==[F(-1,4),F(-3,2),F(-19,16),F(11,16),F(139,64)]
assert q188(k,1)==k*q188(1,1) and k!=1-k
assert F(1,16)-r[3]==F(25,16)
assert 2*9+30==48 and 2*5+30*5==160

# Q 对照移动窗口、经历均衡度与配对上界。
assert {sum(i<14 for i in s) for s in itertools.combinations(range(16),13)}=={11,12,13}
assert -sum((x/16)*math.log2(x/16) for x in [8,4,2,2])/2==0.875
q=0
for a in [5]*3+[1]*3:
    q=max(0,q+a-2)
assert q==6
scores=[78,81,81,84,87,69,24,54]
assert [statistics.mean(scores[i:i+3]) for i in range(6)]==[80,82,84,80,60,49]

# R 恢复拍数，校准误差，四组计数的共同纠正范围。
assert [next(i for i in range(30) if 8*a**i<=1) for a in (F(1,2),F(4,5))]==[3,10]
assert F(abs(9-7)+abs(6-8),20)==F(1,5)
assert (18/F(9,10),8/F(1,10))==(20,80)
assert {len(set(range(6))-{a}-set(b)) for a in range(10) for b in itertools.combinations(range(10),2)}=={3,4,5,6}

# S 裕量、带外翻转、恢复前驱与分层加权。按十分之一为一步。
assert sum(100-x for x in [72,91,97,96,88,86,79,74])==117
r=[2,1,-1,1,-1,1,-.3,.1]
assert sum(a*b<0 and min(abs(a),abs(b))>.5 for a,b in zip(r,r[1:]))==4
assert [F(4-w,11+w) for w in [1,5]]==[F(1,4),F(-1,16)]
s=set(range(-5,6))
for b in (13,21,29):
    s={x for x in range(-40,41) if any(all(x+u+w in s for w in range(-2,3)) for u in range(-10,11))}
    assert s==set(range(-b,b+1))
assert not any(max(abs(x+u) for x in [-10,10])<=3 for u in range(-10,11))
assert [sum(w*x for w,x in zip([20,30,10,25,15],row)) for row in [[8,9,5,7,6],[9,10,8,8,8]]]==[745,880]

# T 证据交集与提交时刻。
assert [c for c in (116,156) if c<=130]==[116]
assert 9-(7+0.5)==1.5
assert {len(set(range(8)).intersection(a,b)) for a in itertools.combinations(range(10),7) for b in itertools.combinations(range(10),6)}==set(range(1,7))

# U 库存、压力跨界、阈值和探针。
for cycle in (0,5):
    h=10+(1+cycle)-(5+cycle)+2
    l=4+(3+cycle)-(1+cycle)+1-2
    assert (h,l,2+2)==(8,5,4)
assert [54+4*x-(60+2*x) for x in (0,3,4)]==[-6,0,2]
w=F(1,5)
seq=[]
for target in (1,1,0,0):
    w=(target+w)/2
    seq.append(w)
assert seq==[F(i,5) for i in (3,4,2,1)]
assert not any(s+a>7 and s+b<3 for s,a,b in itertools.product(range(11),range(-2,3),range(-2,3)))
assert [sum(t) for t in [(3,5,1,1),(2,1,2,1),(1,1,5,2),(1,1,1,1)]]==[10,6,9,4]
assert sum((5,3,5,5))==18 and sum((5,5,5,4))==19

# V 方向信息、测点误差端点、配对差与混淆矩阵。
for alpha in [F(i,10) for i in range(11)]:
    assert max(alpha*p+(1-alpha)*(1-p) for p in [F(i,100) for i in range(101)])==max(alpha,1-alpha)
d=[z-y for z in [98,102] for y in [65,75]]
assert (min(d),max(d))==(23,37)
assert statistics.mean(y-x for x,y in zip([0,1,-1,2],[7,9,5,9]))==7
assert 3+2+1+2==8 and F(3,3+2)==F(3,5) and F(3,3+1)==F(3,4)

# W 静态协议与第十四至十八刻的木简演练。
assert [F(s)*1000 for s in ('1.25','-0.05','0')]==[1250,-50,0]
assert (F('1.2505')*1000).denominator==2
assert [1000<=t<1300 for t in (999,1000,1200,1300)]==[False,True,True,False]
assert [F(2-3,3),F(6-5,6),F(4-8,8)]==[F(-1,3),F(1,6),F(-1,2)]
def scoreW(t,a,b,q):
    d=(1-a/math.hypot(a,b))/2
    return 0.5*d+0.3*q+0.2*min(1,(t-12)/4)
assert all(isclose(scoreW(*row),s) for row,s in zip([(12,1,0,0),(14,3,4,0),(16,0,1,0),(18,0,1,.5)],[0,.2,.45,.6]))
assert [19+2+j+2 for j in (0,2)]==[23,25]

# X 首次正收益、样本半宽及条件绑定。
assert [next(n for n in range(1,20) if 6*n-48-6*(n//4)-int(n>=11)*cost>0) for cost in [0,10]]==[11,13]
assert statistics.mean([5,4,4,3,2,-6])==2 and statistics.median([5,4,4,3,2,-6])==3.5
assert [math.ceil(72*log(40*m)) for m in (1,5)]==[266,382]
y=[i!=j for i,j in itertools.product([0,1],repeat=2)]
assert sum(a==b for a,b in zip(y*2,(y[1:]+y[:1])*2))==4
assert [[sum(2+c+d<=5 for c in costs) for costs in [[3]*8,[1]*4+[3]*4,[1]*8]] for d in [0,1,3]]==[[8,8,8],[0,4,8],[0,0,0]]

# Y 留出集的八个二元结果与触地残差。
assert (11-2,11-2-6,4-3)==(9,3,1)
for y in itertools.product((0,1),repeat=8):
    m=sum(y[:4])+4-sum(y[4:])
    b=sum((p-z)**2 for p,z in zip([F(5,6)]*4+[F(1,6)]*4,y))/8
    assert b==F(m+25*(8-m),288)
    assert (b<F(1,4))==(m>=6)
    if m==6:
        assert b==F(7,36) and F(1,4)-b==F(1,18)
    elif m==5:
        assert b==F(5,18)
