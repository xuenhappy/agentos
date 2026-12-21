#!/usr/bin/env python3
"""第77–103章及第49A章独立复核。标准库运行，不使用训练结果文件。"""
import math as m
from itertools import product, permutations, combinations
from fractions import Fraction as F
from statistics import mean
from collections import Counter
def eq(a,b):
    assert m.isclose(a,b,rel_tol=1e-9,abs_tol=1e-10),(a,b)


# 第77章
# 杯子轨迹及事件检测
eq(m.dist((10,8),(13,12))-2,3)
assert m.dist((10,8),(12,9))-2 < 2
eq(sum(a*b for a,b in zip((.2,.3,.1,.3,.1),(.5,.9,.4,1,.7))),.78)
edges=({0:.95,1:.84},{0:.93})
def best(edges):
    return max(sum(row.get(i,0) for row,i in zip(edges,p))
               for p in product(*(list(row)+[None] for row in edges))
               if len(set(p)-{None})==sum(i is not None for i in p))
eq(best(edges),1.77)
eq(best([{0:1,1:.99,2:.98}]+[{0:1,1:.99}]*2),2.97)
eq(best([{0:1,1:.99}]*3),1.99)
alloc=((l,d,b) for l in range(30,81) for d in range(20,101-l) for b in range(101-l-d))
assert max(alloc,key=lambda p:p[0]+p[1]+2*p[2])==(30,20,50)

# 第78章
# 精确衰减、切分、凝聚矩与撤回
def decay(mass,g,rate,t):
    return mass*m.exp(-rate*t)-g*m.expm1(-rate*t)/rate if rate else mass+g*t
k=m.log(2)/2
eq(decay(decay(8,0,k,2)+2,0,k,2),3)
eq(decay(8,k,k,2*m.log2(7)),2)
eq(decay(8,2,0,2),12)
def sse(xs):
    return sum((F(x)-F(sum(xs),len(xs)))**2 for x in xs)
x=(1,1,2,8,9,9)
assert sse(x)==82 and [sse(x[:j])+sse(x[j:]) for j in (2,3,4)]==[34,F(4,3),34]
assert 3*4**2-(2**2+2*5**2)==-6
obs=[(0,1),(2,3),(4,1),(6,5)]
assert [mean(y for y,n in group) for group in (obs[:2],obs[2:])]==[1,5]
assert mean(y for y,n in obs[3:])==6
assert [sum(n*y for y,n in g)/sum(n for y,n in g) for g in (obs[:2],obs[2:])]==[1.5,34/6]

# 第79章
# 导数、归一化与写入资格
def sigmoid(x):
    return 1/(1+m.exp(-x))
def df(f,x,h=1e-5):
    return (f(x+h)-f(x-h))/(2*h)
for y in (0,1):
    eq(df(lambda t:-m.log(sigmoid(t if y else -t)),.4),sigmoid(.4)-y)
eq((1-.8)**3,.008)
eq((.6*2+.3*8)/.9,4)
eq((1.2*2+.3*8)/1.5,3.2)
for features,v in [((0,.4,.5,.8,1,.8),-3.3),((.9,.9,.8,.8,.6,.1),2.4)]:
    eq(sum(a*b for a,b in zip(features,(3,2,1,1,1,-3)))-4,v)
eq(-100/(100/102)+2/(1-100/102),0)

# 第80章
# 用标量化的第二个输出复核 LoRA 双因子同步更新
a,b,c=1.,-1.,0.
for step,target in enumerate([2.,3.78125]):
    z=3*a+b
    grad=1+c*z-5
    a,b,c=a-3*c*grad/8,b-c*grad/8,c-z*grad/8
    eq((1+c*(3*a+b)-5)**2/2,target)
eq(3*a+7*b,0)
def activation_opt(cost):
    plans=[]
    for x,y,z in product((0,1),repeat=3):
        need=(3*(x or y)+2*x+6*y+5*z,2*(x or y)+2*x+5*y+cost*z,10*(x or y)+6*x+23*y+18*z)
        if all(a<=b for a,b in zip(need,(12,9,40))):
            plans.append(6*x+6*y+7*z)
    return max(plans)
assert [activation_opt(i) for i in (4,6)]==[13,12]

# 第81章
# 稳定度、分层预测、判别开销、回本窗
eq(round(.75+(.2-.75)*m.exp(-4),3),.740)
assert (1-F(1,3))*F(1,36)+F(1,3)*F(25,36)==F(1,4)
assert 9+15*F(1,15)==10
def choose_loss(w,qwet,qdry):
    return .15+w*(.6*(1-qwet)+1.7*qwet)+(1-w)*.4*qdry
eq(choose_loss(.5,.1,0),.505)
eq(choose_loss(.5,0,.1),.47)
assert 4*(1-2**(-2))==3 and 2<3
def confirmed(d):
    return next(i for i in range(3,len(d)+1) if max(d[i-3:i])<=1),sum(d)
assert confirmed([5,4,1,3,2,1,0,0])==(8,16)
assert confirmed([5,2,1,1,0,0,0,0])==(5,9)

# 第82章
# 配对、不配对和权重变化
eq(mean((81/90,2/5,1/5)),.5)
cells=[(x,88-x,90-x,x-78) for x in range(101) if min(88-x,90-x,x-78)>=0]
assert sorted(a+b for _,a,b,_ in cells)==list(range(2,23,2))
old=(.8,.95,.9)
new=(.9,.65,.8)
weights=(.8,.1,.1)
eq(sum(max(0,x-y)*w for x,y,w in zip(old,new,weights)),.04)
eq(sum((y-x)*w for x,y,w in zip(old,new,weights)),.04)
# 旧速度能在零信用下推动候选，显式权限拦截提交
before,velocity,gate=4,2,0
candidate=before+velocity/2+gate*3
assert candidate!=before and (candidate if gate else before)==before

# 第83章
# 同点异速，有限观测摘要与折现
eq(df(lambda t:(1+2*t)**2+3*(1-2*t)**2,0),-8)
def loss83(xs,v):
    return mean((x-v)**2 for x in xs)
for x,y in product(range(9),repeat=2):
    eq(loss83([x,y],2)-loss83([x,y],4),4*((x+y)/2-3))
assert loss83([5,3],4)==1 and loss83([0,8],4)==16
eq(mean([5,5,3]),13/3)
eq(round(sum(4/2**t for t in (1,2))+4*(1-1/4)/m.log(2)-10,2),-2.67)

# 第84章
# 学习操作图及验证成本
def close84(roads,index):
    if not roads[1-index]:
        return roads
    return tuple(False if j==index else on for j,on in enumerate(roads))
old=(True,True)
left,right=close84(old,0),close84(old,1)
assert any(left) and any(right) and not any((left[0],right[1]))
assert close84(left,1)==left and close84(right,0)==right
eq(-1-.9+.81*10,6.2)
eq(4*.8*(1-2*.1)-1,1.56)
assert .6+.2<1<.9+.2
for H,b in ((30,389.5),(5,86.5)):
    eq(round(12*H*(1-2**(-60/H))/m.log(2),1),b)
def radius(n):
    return m.sqrt(2*m.log(100)/n)
assert .11<radius(1000)+.03<.14
assert radius(1440)<.08<radius(1439)
eq(round(radius(288),3),.179)

# 第85章
# 限额、跨夜禁行、回放、调度价值与分层检验
v=[(3*a+b)/4 for a,b in zip((.6,-.2,.8),(.2,.6,-.4))]
for a,b in zip(v,(.5,0,.5)):eq(a,b)
eq(v[0]*.2/m.hypot(*v),.2/m.sqrt(2))
overlap=lambda a,b:max(a,22)<min(b,34)
assert overlap(33,33.2) and not overlap(34,35) and not overlap(33,33) and 22<=33<34
for j,b in zip((4,2,1),(-2.048,-3.2,-4)):eq(-5*.8**j,b)
assert [c-d-a+b for a,b,c,d in [(8,0,8,0),(8,8,8,0)]]==[0,8]
assert [100-(8+12+5+4+3),96-(6+3+2+6+1)]==[68,78]
eq((1-.6*4)**2,1.96)
eq((1-.2*4)**2,.04)
assert 2**-3<.25<2**-1.5
for count,expected in [(12,.15),(6,.30),(14.4,.09)]:eq((count*.05+(16-count)*.45)/16,expected)

# 第86章
# 调度权限、暴露与反馈
import cmath
eq((99*10+100)/100**2,.109)
eq(.01*100,1)
eq(.01*5,.05)
assert m.ceil(3/(1-.2))==4
eq(min(.06,2*.04),.06)
for a in (.1,.25,.4,.99,1,1.2):
    roots=[(1+sign*cmath.sqrt(1-4*a))/2 for sign in (-1,1)]
    eq(max(map(abs,roots)),m.sqrt(a) if a>.25 else max(r.real for r in roots))
    assert (max(map(abs,roots))<1-1e-9)==(a<1)
A86=lambda v:(2*v[1],0)
B86=lambda v:(0,2*v[0])
assert A86(A86((1,2)))==B86(B86((1,2)))==(0,0)
assert B86(A86(B86(A86((0,1)))))==(0,16)
p=sigmoid(.3)
eq(df(lambda x:3*sigmoid(x)-2*(1-sigmoid(x)),.3),sum((a-p)*v*prob for a,v,prob in [(0,-2,1-p),(1,3,p)]))

# 第87章
# 多通道信用，归一化与两跳账
credits=(6,-2,-4,-2,3,-1)
assert sum(credits)==0 and sum(map(abs,credits))==18
assert sum([6,F(8,3),F(4,3),2])==12
assert F(1,4)/(F(1,4)+F(1,2))==F(1,3) and 1/(1+F(1,2))==F(2,3)
eq(2**(-23/2)/2**(-3/2),1/1024)
eq(round(1/(1+2**(-3/2)),3),.739)
def split87(x,p):
    assert all(sum(r)<=1 and min(r)>=0 for r in p)
    y=[sum(a*b for a,b in zip(x,r)) for r in zip(*p)]
    reserved=sum(a*(1-sum(r)) for a,r in zip(x,p))
    assert sum(y)+reserved==sum(x)
    return y,reserved
rel,u=split87([12,1],[(F(2,3),),(0,)])
leaves,v=split87(rel,[(F(1,4),F(1,2))])
assert (leaves,u,v)==([2,4],5,2)
assert split87([6,3],[(F(1,2),F(1,3),0,F(1,6)),(0,F(1,3),F(2,3),0)])[0]==[3,3,2,1]
assert 9/128<.1<9/64
assert ((4-4+9-5)/2,(5-4+9-4)/2)==(2,3)

# 第88章
# 滚动窗口，核验抽样及受限共同改善
epoch=(-1,1,7,1439,1441,1442)
window=lambda t:sum(t-1440<k<=t for k in epoch)
assert max(map(window,epoch))==max(map(window,range(-2,3000)))
for row in ((.8,1,.5,.8,.7,.4),(.6,.9,.9,.5,.5,.2)):
    eq(round(sigmoid(sum(row[:5])-2*row[5]),3),.953)
eq(.8*.75**4+.2,.453125)
eq((2/.1+3/.5)/1000,.026)
for p in (.1,.5):
    eq(p*(1/p-1)**2+(1-p),(1-p)/p)
assert max(min(2*x,2*y-x) for x in range(-45,46) for y in range(-30,31) if x*x+y*y<=75**2)==40
assert F(40,300)==F(2,15)

# 第89章
# 时间配置、截断、通量、有限递归
trial89=lambda x:6*m.sqrt(x)+3*m.sqrt(30-x)
assert max(range(31),key=trial89)==24 and abs(df(trial89,24))<1e-8
assert (51-42)-(36-40)==13
assert -5+8*F(5,8)==0
assert [round(20*.9**t,3) for t in (40,50)]==[.296,.103]
eq(22-(25*.75+19*.25),-1.5)
for v in product(range(3),repeat=3):
    flux=[0]+[.2*l-.1*(r-l) for l,r in zip(v,v[1:])]+[0]
    out=[.9*x+flux[i]-flux[i+1] for i,x in enumerate(v)]
    eq(sum(out),.9*sum(v))
    assert min(out)>=0
    eq(out[0],.6*v[0]+.1*v[1])
    eq(out[2],.3*v[1]+.8*v[2])
for b,d in product(range(4),range(5)):
    assert sum(b**k for k in range(d+1))==(d+1 if b==1 else (b**(d+1)-1)//(b-1))
assert [(-1+6+3+i-25)/4 for i in (15,27,23)]==[-.5,2.5,1.5]

# 第90章
# 区间撤回、维护、信息收益与退出
ranges90=[(8,10),(9,11),(10,12)]
check90=lambda x,items:sum(a<=x<b for a,b in items)
assert [check90(x,ranges90) for x in range(8,12)]==[1,2,2,1]
assert [check90(x,ranges90[1:]) for x in range(8,12)]==[0,1,2,1]
assert [next(n for n in range(400) if n*(8-12*p)>600) for p in (0,.25,.5)]==[76,121,301]
assert [8*n-600-40*(n//20) for n in (90,95,96,100)]==[-40,0,8,0]
assert [140*a-180*b-20 for a,b in ((1,0),(.8,.2),(.6,.4))]==[120,56,-8]
eq(round(-30*m.log2(1-m.log(2)/2),2),18.42)
eq(round(5*m.log2(6),2),12.92)
eq(round(50/m.log(2)-10*m.log2(6)-180,1),-133.7)
assert 68+4==72 and 68+16==84 and 68+16+4+12==100

# 第91章
# 参照恢复、模二环空间及告警
assert [20*7/l for l in (14,20)]==[10,7]
edges91=[(i,i+1) for i in range(5)]
for extra,dim in [([],0),([(0,5),(0,3),(1,4),(2,5)],4)]:
    edges=edges91+extra
    even=0
    for bits in product((0,1),repeat=len(edges)):
        if all(sum(b for b,e in zip(bits,edges) if v in e)%2==0 for v in range(6)):
            even+=1
    assert even==2**dim
assert 6+5+1==12 and 6+9+2*4+2==25
assert mean([(-1)**j-3 for j in range(8)])==-3
streak=0
scores=[]
for value in (9,7,7,7,10):
    dist=abs(value-10)
    streak=streak+1 if dist>=2 else 0
    scores.append((min(4,dist)+min(2,streak)+1,streak>=3))
assert scores==[(2,False),(5,False),(6,False),(6,True),(1,False)]

# 第92章
# 正则化收缩与控制延迟
for l in (0,.2,1,4):
    v=1/(1+l)
    score=lambda z:(1-z)**2+l*z*z
    eq(score(v),l/(1+l))
    eq(df(score,v),0)
eq(.9*16/18+.1/2,.85)
eq(.9*8/9+.1*5/10,.85)
trace92=[1.,1.]
for target in (-.2,-1.4,-1.16,.52,1.912,1.288,-1.0064,-2.552,-1.34432):
    trace92.append(trace92[-1]-1.2*trace92[-2])
    eq(trace92[-1],target)
assert min(range(-4,5),key=lambda c:2*abs(c+3))==-3
v=1
for k in range(1,9):
    v=v/2 if k%3==0 else v+.75
eq(v,2.875)
for j in range(2):eq(df(lambda x:(x,1)[j],.5),1-j)

# 第93章
# 三轮迭代只让一项达标
v=F(0)
for j in range(3):
    x=1+v/2
    v=-x/2
assert abs(v+F(2,5))==F(1,160) and abs(x-F(4,5))==F(1,80)
def run93(theta,order):
    h,e,g=0,(),2
    history=[]
    for i,y in enumerate((4,4,0,0,-2,-2,0,0),1):
        if i!=4:
            vals={}
            for role in order:
                if role=='W':vals[role]=h+max(-g,min(g,y+theta-h))
                if role=='M':vals[role]=e if i==5 else (e+(h,))[-3:]
                if role=='C':vals[role]=1 if max(map(abs,e+(h,)))>=3 else 2
            h,e,g=map(vals.get,"WMC")
        history.append((h,e,g,h if i in (2,6,8) else None))
    return history
for t in (0,1):
    seq=run93(t,'WMC')
    assert all(run93(t,p)==seq for p in permutations('WMC'))
    assert [r[0] for r in seq]==[2,4,2,2,1,0,t,t]
    assert [r[1] for r in seq]==[(0,),(0,2)]+[(0,2,4)]*3+[(2,4,1),(4,1,0),(1,0,t)]
    assert [r[2] for r in seq]==[2,2]+[1]*6
    assert [r[3] for r in seq if r[3] is not None]==[4,0,t]
for n in (1,2,4):
    width=6/n
    eq(.36-sum(.02*i*width**2 for i in range(n)),.01*width**2*n)

# 第94章
# 有限核验、见证动作、四组干预
def viability94(second):
    viable=set(range(7))
    actions=[]
    for i in (2,1,0):
        choices={x:next((c for c in ((2,) if second and i==1 else (2,1)) if {x-c,x-c-1}<=viable),None) for x in range(7)}
        actions.insert(0,choices)
        viable={x for x,c in choices.items() if c}
    return viable,actions
assert not viability94(True)[0]
states94,policy94=viability94(False)
assert states94=={6}
prob94=0
for shocks in product((0,1),repeat=3):
    amount=6
    for j,w in enumerate(shocks):
        amount-=policy94[j][amount]+w
        assert amount>=0
    if sum(shocks)<=2:
        prob94+=F(1,4)**sum(shocks)*F(3,4)**(3-sum(shocks))
assert prob94==F(63,64)
assert max(3*x+2*y+4*(x*y>0) for x,y in product(range(3),repeat=2) if x+y<=2)==9
for a,b,K in product(range(7),range(3),(0,14,20,24,30)):
    reads=6-a+b
    net=10*(8-a-b)-4-2*reads-10-K
    assert net-40-10+20==24-8*a-12*b-K
eq(5*(.9+.81)-9,-.45)

# 第95章
# 两种替换的状态及输出比较
def transitions95(a,b,u):
    new=max(-2,min(2,a+u))
    return (new,a),(new if u else a, a if a!=b else b),(new,new)
state95=event95=0
for a,b,u,r,p,v in product(range(-2,3),range(-2,3),(-1,0,1),*[range(2)]*3):
    ref,sparse,local=transitions95(a,b,u)
    assert ref==sparse
    state95+=ref!=local
    event95+=bool(r and p and v and (ref[1]>=1)!=(local[1]>=1))
assert (state95,event95)==(320,10)
for case,ticks in enumerate(([2,3],[2,3],[1,2])):
    a=b=0
    outputs=[]
    for t,u in enumerate((1,0,-1,0),1):
        a,b=transitions95(a,b,u)[case]
        if b>=1:
            outputs.append(t)
    assert outputs==ticks
assert 8+4+6+5+10+3+11+2*2==51
eq(.002/(1-.8),.01)

# 第96章
# 区间、时限、复用与五候选选择
assert round(5.8/2.1,3)==2.762
assert 5.8/2.1-1<1.8<6/2-1
window96=10*m.log2(.96/.8)
assert round(window96,2)==2.63 and round(window96-.75,2)==1.88
assert [round(.96*2**(-x/10),3) for x in (2,2.75)]==[.836,.793]
assert 300+900+40+210==1450 and 1450-40>1200
assert next(n for n in range(10) if 40+8*n<16*n)==6
assert 58*5==200+18*5==290
assert 200+18*6<58*6<200+18*6+41
eq(.6*2+.4*(-2)-.05*10,-.1)
options96=[(5000,0,100,6,30,1),(1150,40,96,5,30,1),(320,45,95,3,30,1),(1450,15,99,1,2,1),(400,70,89,2,0,0)]
for limit,want in ((1200,[1,2]),(600,[2]),(300,[])):
    assert [i for i,(d,e,q,n,t,p) in enumerate(options96) if d<=limit and e<=50 and q>=95 and n<=6 and t>=1 and p]==want

# 第97章
# 注意分配、调用路径和共同动作
for B in range(7):
    optimum=min(B,(2*B+1)/3)
    def U97(x):
        return 4*m.log(1+x)+2*m.log(1+B-x)
    eq(max(U97(x/60) for x in range(60*B+1)),U97(optimum))
assert max(3,2)+2+2==7
assert (18+72,64+19)==(90,83)
assert round(m.log(2)/30,4)==.0231
rows97=[{0,1},{1,2},{0,2}]
assert all(a&b for a,b in combinations(rows97,2)) and not set.intersection(*rows97)
def counts97(delay,labels=(0,0,1),durations=(2,2,2)):
    return [tuple(sum(a in row and delay+1+d<=5 for row,x in zip(rows97,labels) if x==z)
                  for a,d in enumerate(durations)) for z in sorted(set(labels))]
assert counts97(0,(0,0,0))==[(2,2,2)]
assert counts97(1)==counts97(2)==[(1,2,1),(1,0,1)]
assert counts97(3)==[(0,0,0)]*2
assert counts97(2,durations=(3,2,2))[1]==(0,0,1)
for p in [F(i,100) for i in (1,10,49)]:
    def expected97(policy):
        return sum((p if flip else 1-p)*(policy[(i==2)^flip] in row)/3 for i,row in enumerate(rows97) for flip in (0,1))
    assert max(map(expected97,product(range(3),repeat=2)))==1-2*p/3

# 第98章
# 独立建立五个临时库，核对模型语义。回调次数随引擎与编译配置而变化。
import sqlite3
from contextlib import closing
def query98(n,owner,start):
    sql='SELECT k, cost FROM jobs WHERE owner=? AND day>=? ORDER BY k'
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE jobs(k INTEGER PRIMARY KEY, owner, day, cost)')
        db.executemany('INSERT INTO jobs VALUES(?,?,?,?)',
            ((i,i//100,i%100,(i//100+3*(i%100))%17) for i in range(100*n)))
        counts=[]
        for indexed in (False,True):
            if indexed:
                db.execute('CREATE INDEX trial ON jobs(owner,day)')
            args=(owner,start)
            list(db.execute('EXPLAIN QUERY PLAN '+sql,args))
            ticks=0
            def count98():
                nonlocal ticks
                ticks+=1
                return 0
            db.set_progress_handler(count98,1)
            lines=db.execute(sql,args).fetchall()
            db.set_progress_handler(None,0)
            assert lines==[(owner*100+d,(owner+3*d)%17) for d in range(start,100)]
            counts.append(ticks)
        return tuple(counts)
measured98=[query98(*case) for case in ((2,0,90),(4,0,90),(8,6,90),(12,1,90),(1,0,0))]
original98=[(843,140),(1443,140),(2641,140),(3843,140),(813,1219)]
if measured98!=original98:
    print("第98章当前 SQLite 环境计数不同",sqlite3.sqlite_version,measured98)
assert 4*703-2*406-2000==0
assert 9+9*F(1,9)==10
for body,expected in [('A',[2,1.5,1,.5,.5]),('B',[2,1.5,1,2.5,1])]:
    cases98=[]
    for old,wet in product((False,True),repeat=2):
        risk=wet if body=='A' else not wet
        cases98.append([1 if act else 4*risk for act in (False,old,True,wet,wet or body=='B')])
    assert list(map(mean,zip(*cases98)))==expected
for label in (0,1):
    assert (F(1,2)-label)**2-(F(1+4*label,6)-label)**2==F(2,9)
for threshold,count in ((F(1,2),4),(F(1,4),14)):
    assert next(n for n in range(16) if F(5,6+n)<=threshold)==count

# 第99章
# 三档等待下的五种放置。首次编表费只入批次总账。
labels99=(0,1,1,0)
def report99(method,delay):
    total=8 if method in (3,4) else 0
    hits=new=0
    for i in range(8):
        j=i%4
        y=labels99[(j+(method==3))%4]
        t=2+delay+(1 if method>=3 or method==1 and i<4 else 3)
        ok=y==labels99[j] and t<=5
        total+=t
        hits+=ok
        new+=ok and i>=4
    return hits,total,new
for method,(base,mid,late,new) in enumerate(((8,0,0,0),(8,4,0,0),(8,0,0,0),(4,4,0,2),(8,8,0,4))):
    for d,s in zip((0,1,3),(base,mid,late)):
        hits,cost,seen=report99(method,d)
        assert (hits,cost)==(s,(40 if method in (0,2) else 32)+8*d)
        if d==1:
            assert seen==new
for u in range(6):
    for v in range(6-u):
        weights=(F(u,5),F(v,5),F(5-u-v,5))
        diff=sum(w*(report99(4,d)[0]-report99(1,d)[0]) for w,d in zip(weights,(0,1,3)))
        assert diff==4*weights[1]
assert '0100111011'.find('111')+2==6
assert mean(sum(t>i for i in range(10)) for t in [2,3,m.inf,m.inf])==6.25
eq((3+3-12)/5,-1.2)
assert 1+2+3+2+2>8>=1+2+2

# 第100章
# 误差边界、往返可达图、软硬终点
eq(600*.05*(1-1/3),20)
positions={0}
for step in (1,2):
    positions={1-i for i in positions}
assert positions=={0}
for lam in (F(1,10),F(1),F(2),F(4)):
    p=2/(2+lam)
    assert (1-p)**2+lam*p*p/2==lam/(2+lam)<lam/2
    for a,b in product(range(21),repeat=2):
        x,y=F(a,20),F(b,20)
        assert max(0,1-x-y)**2+lam*(x*x+y*y)>=lam/(2+lam)
for lo,hi,center in ((800,848,824),(505,529,517)):
    lands=[x for x in range(lo,hi+1) if all(lo<=x+a+b<=hi for a,b in product(range(-4,5),range(-3,4)))]
    assert lands==list(range(lo+7,hi-6)) and center in lands
assert not any(all(done+again==1 for done in range(2)) for again in range(2))

# 第101章
# 投影宽度、转移率及识别次序
theta101=m.atan(1/.6)
eq(m.sin(theta101)+.6*m.cos(theta101),m.hypot(1,.6))
assert round(m.hypot(1,.6),3)==1.166>1.10
assert [F(b-a,b) for a,b in [(12,15),(8,16)]]==[F(1,5),F(1,2)]
def entropy101(seq):
    return -sum((n/len(seq))*m.log2(n/len(seq)) for n in Counter(seq).values())
for k,expected in [(1,.5),(16,5/6)]:
    triples=list(product((0,1),(0,1),range(k)))
    X=[(x,z) for x,y,z in triples]
    Y=triples
    info=entropy101(X)+entropy101(Y)-entropy101(list(zip(X,Y)))
    eq(info/entropy101(Y),expected)
    eq(info/entropy101(X),1)
assert F(3+2+2,10-2)==F(7,8)
assert round((.8*.9*.75*.7)**.25,4)==.7841
eq(.25*(3+1/100),.7525)
for seq in set(permutations((4,4,F(1,4)))):
    odds=1
    prob=[]
    for ratio in seq:
        odds*=ratio
        prob.append(F(odds,1+odds))
    assert prob[-1]==F(4,5) and (max(prob)>.9)==(seq[:2]==(4,4))
assert (len(set(range(8,15))-set(range(12))))/6==.5

# 第102章
# 跨窗超限与快慢模型
assert 48*1000*2*4==384000 and 5**14==6103515625
def summary102(s):
    return len(s),len(s)-len(s.lstrip('1')),len(s)-len(s.rstrip('1')),max(map(len,s.split('0')))
def merge102(U,V):
    n,a,b,c=U
    k,d,e,f=V
    return n+k,a+(a==n)*d,e+(e==k)*b,max(c,f,b+d)
for n in range(8):
    for bits in product('01',repeat=n):
        s=''.join(bits)
        for i in range(n+1):
            for j in range(i,n+1):
                A,B,C=map(summary102,(s[:i],s[i:j],s[j:]))
                assert merge102(merge102(A,B),C)==summary102(s)==merge102(A,merge102(B,C))
assert min(max(2+4,2),3)==3 and min(2,3)==2
for a,b in product(range(-2,3),repeat=2):
    assert max(a*x+b*y for x,y in product((-3,3),(-2,2)))==3*abs(a)+2*abs(b)
assert 1+2+4+12+2+1==22
eq(5-2.4-1.3,1.3)
def bound102(t):
    return .01+.99*m.exp(-t/.02)
eq(bound102(.02*m.log(99)),.02)
assert round(bound102(.1),4)==.0167 and bound102(.05)>.02
assert 430-80==350 and 120 in range(300) and 300 not in range(300)

# 第103章
# 公共参考分组、读数规范化和能力界
assert set.intersection({'a','b'},{'b','c'})=={'b'}
assert (1124-100)*360/4096==90
assert (824+40,517-200+80)==(864,397)
eq((80-20)/1000*.5,.03)
slopes103=[F(80+b-72-a,200) for a,b in product((-5,5),repeat=2)]
assert (min(slopes103),max(slopes103))==(F(-1,100),F(9,100))
allowed103=[r for r in range(81) if all(20<=r+e<=80 and (r+e)*(150+f)<=8000 for e,f in product((-2,2),(-10,10)))]
assert allowed103==list(range(22,49))
assert 52*153==7956<8000<52*160
assert len(set(range(6))^set(range(2,7)))==3
eq(4/5,.8)

# 第49A章
# 交接比特数、向量载荷、分块读出、两级掩码与配对。
sizes49 = [sum(m.comb(8,k) for k in range(h+1)) for h in (2,3)]
assert sizes49==[37,93] and [(s-1).bit_length() for s in sizes49]==[6,7]
assert (256+2*512+2*256+64)*1024*2==3801088==3.625*2**20
peak=None
z=v=0
for block in (((1,2),(2,5)),(),((4,8),)):
    if not block:continue
    q=max([m.log(w) for w,x in block]+([] if peak is None else [peak]))
    scale=0 if peak is None else m.exp(peak-q)
    z=z*scale+sum(m.exp(m.log(w)-q) for w,x in block)
    v=v*scale+sum(x*m.exp(m.log(w)-q) for w,x in block)
    peak=q
eq(v/z,44/7)
for a,b in ((1,.5),(1,0),(.5,0)):
    rho=(a-b)/(1-b)
    for p in (.1,.4,.8):
        truth=[rho,0,1-rho]
        estimate=[rho*p,rho*(1-p),1-rho]
        eq(sum(x*m.log(x/y) for x,y in zip(truth,estimate) if x),-rho*m.log(p))
assert sum(i==j and a!=b for i,j,a,b in product((0,1),repeat=4))==4
def entropy49(t,bias=0):
    p=1/(1+m.exp(-1/t-bias))
    return -p*m.log(p)-(1-p)*m.log1p(-p)
h=1e-5
for temp in (.5,1,3):
    p=1/(1+m.exp(-1/temp))
    eq((entropy49(temp+h)-entropy49(temp-h))/(2*h),p*(1-p)/temp**3)
assert entropy49(.5,-2)>entropy49(1,-2)
eq(m.exp(-.25)**4,m.exp(-1))
assert [1/F(1,n)-1 for n in (2,101)]==[1,100]
# 混合损失。顺序梯度 (1,0)，编辑梯度 (-3,b)。
for b in (0,1,2):
    low=F(3,12+b*b)
    for i in range(101):
        w=F(i,100)
        assert ((1-4*w>0 and -3*(1-4*w)+b*b*w>0)==(low<w<F(1,4)))
# 依模型的层宽独立数参数；不重跑训练。四行表按异或轨道拆开再穷举。
assert (6+9)*32+3*64+64+4*33*32+33*64+65*32+33*2==9218
assert sum((a+1)*b for a,b in [(79,128),(128,128),(128,64)])==35008
import random
from collections import defaultdict
representatives=list(product(range(4),repeat=3))
random.Random(1209).shuffle(representatives)
holdout=[tuple(x^shift for x in (0,)+r) for r in representatives[48:] for shift in range(4)]
assert len(set(holdout))==64
def encode49(x,b):
    return x//2,(x//2)^(x%2)^b
no_src=defaultdict(Counter)
no_read=defaultdict(Counter)
counts49=[Counter() for _ in range(5)]
for rows,q,a,b,u in product(holdout,range(4),range(4),range(2),range(2)):
    v=rows[q]
    y=encode49((a,v)[u],b)
    no_src[q,a,b,v][y]+=1
    if u:no_read[q,a,b][y]+=1
    for hint in (u,u,u,1-u):
        for tally,chosen in zip(counts49,(0,1,hint,hint*(a!=v),u*(a!=v))):
            tally["ok"]+=encode49((a,v)[chosen],b)==y
            tally["use"]+=chosen
            tally["n"]+=1
for data,n,rate in [(no_src,4096,5/8),(no_read,2048,1/4)]:
    assert sum(sum(d.values()) for d in data.values())==n
    eq(sum(max(d.values()) for d in data.values())/n,rate)
for tally,target in zip(counts49,(.625,.475,.7375,.75625,.94375)):
    assert tally["n"]==16384
    eq((tally["ok"]-.15*tally["use"])/tally["n"],target)
# 归档中三个种子第四步的均方误差，先取比再平均与先平均再取比。
observed49=[(136.93507385253906,10.844313621520996),(110.92154693603516,17.817623138427734),(76.88139343261719,10.671377182006836)]
assert round(mean(a/b for a,b in observed49),6)==8.685732
assert round(sum(a for a,b in observed49)/sum(b for a,b in observed49),2)==8.26
loss49=[]
for a,b,e,f in product(range(11),range(11),range(-2,3),range(-2,3)):
    loss=max(a,b)-(a if a+e>=b+f else b)
    assert loss<=2*max(abs(e),abs(f))
    loss49.append(loss/10)
assert len(loss49)==3025 and max(loss49)==.4
# 六种年界独立回放。无记录不能查，只有回执不能替代结构核定。
for fault,total in zip(["无","无情景","无结构","过期","回执缺失","撤权"],
                        [(4,4,0,4),(0,0,0,0),(0,0,0,4),(4,3,0,4),(3,3,0,4),(4,3,0,4)]):
    replay=[]
    for i,days in enumerate((5,1,5,1),1):
        key=None if fault=="无情景" else i
        queried=key is not None
        signed=queried and not (i==3 and fault=="回执缺失")
        known=signed and fault!="无结构"
        remaining=-1 if i==3 and fault=="过期" else days
        permitted=not (i==3 and fault=="撤权")
        sent=known and permitted and remaining>0
        action="交样" if sent else "待核"
        replay.append((known,sent,action=="送审",queried))
    assert tuple(map(sum,zip(*replay)))==total
