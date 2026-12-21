#!/usr/bin/env python3
"""第23至51章关键算例复核，不涵盖另编49A章。独立推算，无需外部程序。"""
from math import isclose, sqrt, log2, log, exp, ceil, comb, floor
from fractions import Fraction as F
from itertools import product, combinations
def eq(a,b):
    assert isclose(a,b,abs_tol=1e-10), (a,b)

# 第23章 灰色合并与有限读出
eq(min(max(abs(i/100-p) for p in (.1,.7)) for i in range(101)), .30)
eq(.1*.1+.9*.7,.64)
eq(.2*.8-(.1*.9+.3*.7)/2,.01)
for e in product(range(2), repeat=4):
    for d in product(range(4), repeat=2):
        assert sum(d[m]==i for i,m in enumerate(e))<=2

# 第24章 隐藏执行、后验和外援失败
def low_contact(high,low):
    return low*82/(low*82+high*98)
eq(low_contact(8,2),41/237)
eq(low_contact(5,5),41/90)
eq((1+.82)/(2+.82+.98),91/190)
eq(.04+.96*.1**3,.04096)
assert round(41**10/(41**10+49**10),3)==.144
assert round(1-.05**.1,3)==.259

# 第25章 不放回复测及一拍延迟
rem=[3-len({0,2,3}.intersection(pair)) for pair in combinations(range(8),2)]
assert [rem.count(j) for j in (1,2,3)]==[3,15,10]
eq(sum(rem)/len(rem),2.25)
seq=[1,1]
for _ in range(12):
    seq.append(seq[-1]-seq[-2])
assert seq[2:8]==seq[8:]==[0,-1,-1,0,1,1]
assert round((1+.1*log2(.1)+.9*log2(.9))*.6*log(4)*.8,3)==.353

# 第26章 交集、校尺与退回
for cap in (100,72):
    assert len(set(range(54)) & set(range(cap-48,cap)))==102-cap
for d,h,e in [(42,50.29,.5),(43,51.31,.5),(80,88.8,1.5)]:
    w=(d-20)/30
    eq(round(28+30.4*w,2),h)
    eq((abs(1-w)+abs(w))*.5,e)
p=F(9,19)
assert 54+20*p/(1-p)==72

# 第27章 校准、整数判别和撤销
def summary27(d):
    return len(d),sum(d),sum(x*x for x in d)
for d,up in [([3,3],False),([-3,-3],True),([3,-3],True),([2,2],True)]:
    n,s,q=summary27(d)
    assert (n*(52-50)>=s)==up
    eq((q*n-s*s)/n**2,sum((x-s/n)**2 for x in d)/n)
assert summary27([3])==(1,3,9) and summary27([3,-3,3])==(3,3,27)

# 第28章 三对三候选和 SQLite 单库串行裁决
import sqlite3
from itertools import permutations
assert len(list(product(range(3),repeat=2)))==9
assert len(list(permutations(range(3))))==6
for first,second in [('a','b'),('b','a')]:
    db=sqlite3.connect(':memory:')
    db.executescript('create table head(v,e); insert into head values(7,1); create table event(k unique,base,content,v unique); create table outbox(k unique);')
    def apply28(k,v,e,content,fault=False):
        with db:
            db.execute('begin immediate')
            current,epoch=db.execute('select * from head').fetchone()
            if e!=epoch:
                return '旧代'
            prev=db.execute('select base,content,v from event where k=?',(k,)).fetchone()
            if prev:
                return prev[2] if prev[:2]==(v,content) else '异义'
            if current!=v:
                return '过期'
            db.execute('update head set v=v+1')
            db.execute('insert into event values(?,?,?,?)',(k,v,content,v+1))
            if fault:
                raise RuntimeError
            db.execute('insert into outbox values(?)',(k,))
            return v+1
    try:
        apply28(first,7,1,'上',True)
    except RuntimeError:
        pass
    assert db.execute('select v from head').fetchone()==(7,)
    assert db.execute('select * from event').fetchall()==[]
    assert apply28(first,7,1,'上')==8 and apply28(second,7,1,'下')=='过期'
    for count in (1,0):
        assert db.execute('update head set e=e+1 where e=1').rowcount==count
        db.commit()
    assert apply28(first,7,1,'上')=='旧代' and apply28(first,7,2,'上')==8
    assert apply28(first,7,2,'下')=='异义' and apply28('c',8,2,'下')==9
    assert db.execute('select count(*) from outbox').fetchone()==(2,)
    db.close()

# 第29章 四分支边际归因
assert [sum(2**j for j in range(d+1)) for d in (4,3,2)]==[31,15,7]
for q,a,m in product(range(20),range(4),range(12)):
    def v29(s,o):
        return -max(0,q+a-m-3*s-4*o)-2.5*s-o
    ss=(v29(1,0)-v29(0,0)+v29(1,1)-v29(0,1))/2
    oo=(v29(0,1)-v29(0,0)+v29(1,1)-v29(1,0))/2
    eq(ss+oo,v29(1,1)-v29(0,0))
    if (q,a,m)==(8,2,5):
        assert (ss,oo)==(-.5,2)

# 第30章 十个时间步与各截点恢复
bases30=[1]*4+[0]*4+[.25]*2
def resume30(z,bs):
    for b in bs:
        z=b+(z-b)*exp(-.5)
    return z
for cut in range(11):
    x=resume30(0,bases30[:cut])
    eq(resume30(x,bases30[cut:]),.25+((1-exp(-2))*exp(-2)-.25)*exp(-1))
assert round(resume30(0,bases30),6)==.201079
eq(4*6,18+6)
for g in (.1,.8):
    z=2
    for j in range(1,21):
        z+=g*(1+.2-z)
        eq(abs(z-1),(1-g)**j+.2*(1-(1-g)**j))

# 第31章 二值历史与三字段召回
for n in [3,4,8,12]:
    group={}
    out=set()
    for xs in product((0,1),repeat=n):
        first=xs.index(1)+1 if 1 in xs else 0
        group.setdefault((xs[-1],sum(xs)),set()).add(first)
        out.add((sum(xs),first))
    assert (len(group),sum(len(g)>1 for g in group.values()))==(2*n,2*(n-2))
    assert len(out)==1+n*(n+1)//2
dp={0:0}
for m,c in ((3,2),(3,2),(4,3)):
    for k,v in list(dp.items()):
        dp[m|k]=min(dp.get(m|k,100),v+c)
assert dp[7]==5
for n,p in [(1,F(2,3)),(3,F(2,5))]:
    assert (n+2)*p==1+2*F(1,2)

# 第32章 编码、越阈、泄漏与冻结误差
assert comb(64,10)==151473214816 and 9+ceil(log2(comb(64,10)))==47
for w,lag,rate,tail in [(1,1,.6667,.0000060),(4,2,.1587,.03147),(16,6,.0317,.10449)]:
    d=[(i//w)%2-.5 for i in range(64)]
    eq(round(sum(a!=b for a,b in zip(d,d[1:]))*2/189,4),rate)
    assert next(k for k in range(1,64) if sum(a*b for a,b in zip(d,d[k:]))/16<=exp(-1))==lag
    assert abs((1-exp(-4/w))*exp(-12/w)-tail)<.000005
eq((1-.75)*.75**3,27/256)
# E'=2/10, h'=3E，冻结时初值同为0
eq(sum(3*2/10*(k+.5)*.01**2 for k in range(100)),3*2/(2*10))

# 第33章 接触压缩与未定比例
x33=[14 if i==47 else 4 for i in range(100)]
for skip,mean,v in [(100,4.1,True),(47,4.,None),(80,4.101,True)]:
    y=[x for i,x in enumerate(x33) if i!=skip]
    eq(round(sum(y)/len(y),4),mean)
    assert (True if max(y)>8 else None if len(y)<100 else False) is v
eq(100/101-.5,24.75/50.5)
eq(sum(x>8 for x in x33+[3])/101,1/101)
u33=[(1+sum(u))/5 for u in product((0,1),repeat=3)]
assert (min(u33),max(u33))==(.2,.8)

# 第34章 五条增量、概率损失、初次撞桌与取样灵敏度
rows34=[(9,'gate',1),(10,'cmd',1),(32,'fault',3),(34,'fault',2),(35,'fault',None)]
for B in (1,2,7):
    d={}; snaps=[d.copy()]
    for j,(t,k,v) in enumerate(rows34,1):
        d[k]=v
        if not j%B: snaps.append(d.copy())
    for cutoff,w in [(10,None),(32,3),(34,2),(35,None)]:
        truth={k:v for t,k,v in rows34 if t<=cutoff}
        n=sum(t<=cutoff for t,k,v in rows34)
        q,r=divmod(n,B)
        d=snaps[q].copy()
        for t,k,v in rows34[q*B:n]:d[k]=v
        assert d==truth and d.get('fault')==w
        if B==2: assert r==int(cutoff in (32,35))
for p,w in [([.5,.3,.2],.78),([5/35,24/35,6/35],182/1225)]:
    eq(sum((a-b)**2 for a,b in zip(p,(0,1,0))),w)
eq(sqrt(2*.49/9.8),sqrt(.1))
for b,w in [(0,.875),(1,1.5),(-1,.5)]:
    h=0;s=0
    for j in range(3):
        h=.5*h+.5*(int(j==0)+b*h)
        s+=abs(h)
    eq(s,w)

# 第35章 加权投影、留出及迟滞
import random
for w,z in [(1,2),(4,2.6)]:
    eq(w*(z-3)+(z-1),0)
r35=random.Random(35)
for n,ids,successes in [(18,[2,3,1,16,11,7,13,5,12,8],10),(8,[4,14,12,6,1,8,2,17,9,13],4)]:
    a=list(range(20));r35.shuffle(a)
    assert a[:10]==ids and sum(j<n for j in ids)==successes
eq(comb(18,10)/comb(20,10),9/38)
on=False; streak=0; states=[]
for v in [.90,.85,.60,.30,.50,.40,.20]:
    streak=streak+1 if (v<.5 if on else v>.8) else 0
    if streak==2:on=not on;streak=0
    states.append(int(on))
assert states==[0,1,1,1,1,1,0]

# 第36章 方向提案、偏置与反例检测
m36=[v-.04 for v in (.10,.12,.14,.09,.11,.16)]
eq(sum(m36)/6,.08)
w36=.5+min(.02,.2*sum(m36)/6)
eq(w36,.516)
p36=lambda w:1/(1+exp(2*(.2-w)))
assert round(p36(w36),5)==.65294 and round(p36(.5),5)==.64566
assert (1-.0295)**100>.05>(1-.0296)**100
for q in (0,.1,.6,.75,1):
    kl=lambda p:sum(a*log(a/b) for a,b in zip((q,1-q),(p,1-p)) if a>0)
    eq(q-kl(.5)/log(3),(log(2)-kl(.75))/log(3))
    assert kl(.75)>=0

# 第37章 时刻赋值、限时交付和右删失
xs37=[(a,b,c,d) for a,b,c,d in product(range(1,4),range(2,6),range(3,7),range(3,8)) if a<c and a<d]
assert len(xs37)==208 and tuple(map(min,zip(*xs37)))==(1,2,3,3)
assert tuple(map(max,zip(*xs37)))==(3,5,6,7)
assert [sum((b>c)-(b<c)==s for a,b,c,d in xs37) for s in (-1,0,1)]==[136,38,34]
for t,w in [(8,3),(12,1),(15,0),(16,None)]:
    assert max((k for k in range(8) if t+2*k+3<=18),default=None)==w
eq(sum(min(x,6) for x in (2,5,7,90))/4,4.75)

# 第38章 工作区脉冲和四行带符号泄漏
from math import tanh
a=b=0;ready=True; probes=[]
for k in range(1,17):
    u=int(k<=4 or k>=13)
    a,b=.5*a+.25*(b+u),.5*b+.25*a
    if ready and max(a,b)>=.4:probes.append(k);ready=False
    elif max(a,b)<=.2:ready=True
assert probes==[3,15]
w38=((0,.2,.15,-.1),(.45,0,0,.05),(0,.35,0,.1),(0,.1,.3,0))
a38=[exp(-1/t) for t in (1,4,16,64)]
q38=max(a+(1-a)*sum(map(abs,w)) for a,w in zip(a38,w38))
rows38={1:(.787631,.093324,0,0,.367879,.990698),4:(-.270580,.118113,.006876,.000558,.081413,.963307),8:(-.299673,.059326,.011086,.001146,.033962,.927961),15:(.309976,-.008255,.010303,.001642,.008266,.869197),16:(-.305813,.024245,.009513,.001651,.007924,.861112)}
x=[1,0,0,0]; y=[0]*4
for k in range(1,129):
    def step38(v):
        return [a*p+(1-a)*tanh(sum(wj*z for wj,z in zip(w,v))+r) for a,p,w,r in zip(a38,v,w38,[.8*(-1)**(k+1),0,0,0])]
    x,y=step38(x),step38(y)
    diff=max(abs(i-j) for i,j in zip(x,y))
    assert diff<=q38**k and max(map(abs,x+y))<=1
    if k in rows38: assert tuple(round(z,6) for z in x+[diff,q38**k])==rows38[k]
eq(max(.5+.5*1.2/2,.5+.5*.2*2),.8)

# 第39章 有限工作图与保护位置
from collections import deque
def reach39(n,edges,S,L):
    adj=[[] for i in range(n)]
    for i,j in edges:adj[i].append(j)
    seen=set(S);queue=deque((i,0) for i in seen)
    while queue:
        i,d=queue.popleft()
        if d<L:
            for j in adj[i]:
                if j not in seen:seen.add(j);queue.append((j,d+1))
    return seen
for e in product((0,1),repeat=6):
    edges=[a for a,v in zip(permutations(range(3),2),e) if v]
    for s in product((0,1),repeat=3):
        S={i for i,v in enumerate(s) if v}
        check=S
        for L in range(4):
            assert reach39(3,edges,S,L)==check
            check=check.union(j for i,j in edges if i in check)
def cost39(n,m,r):return (8*n+2*m,m,2*n+m+3*r,4*r,r)
for edges,need in [(list(zip(range(39),range(1,40))),(398,39,128,12,3)),([(0,j) for j in range(1,40)],(398,39,239,160,40)),(list(combinations(range(40),2)),(1880,780,980,160,40))]:
    assert cost39(40,len(edges),len(reach39(40,edges,{0},2)))==need
for dense,lim in [(0,30),(1,17)]:
    assert max(n for n in range(1,41) if all(x<=b for x,b in zip(cost39(n,comb(n,2) if dense else n-1,n),(600,150,450,120,30))))==lim
assert [ceil(40-log2(x+1)) for x in (40,30)]==[35,36]

# 第40章 局部事件、试探与准入
eq(12/600,.02); eq(3600/600,6); eq(980-40-100-.02*5000,740)
assert round(1+.1*log2(.1)+.9*log2(.9),3)==.531
for reset40 in (0,1):
    risk40=2
    for o in range(2):
        joint=[sum(.5*(.5*(o==x) if reset40 else (.9 if o==x else .1)*(y==x)) for x in range(2)) for y in range(2)]
        eq(sum(joint),.5)
        risk40+=10*min(joint)
    eq(risk40,7 if reset40 else 3)
from itertools import permutations
for order in permutations(zip('ABCDEF','BHUSTH',(3,2,5,2,9,1),(12,13,10,11,14,9))):
    reserves={'B':3,'H':2}
    budget=8
    chosen=[]
    for step in (0,1):
        for i,src,c,d in sorted(order,key=lambda a:a[3]):
            if d<10 or i in chosen or c>budget: continue
            if step==0:
                if c>reserves.get(src,0): continue
                reserves[src]-=c
            budget-=c
            chosen.append(i)
    assert ''.join(chosen)=='ABD' and budget==1

# 第41章 界面计量、读出与更新
assert 75//8==9 and 2*(11.5//2.5)==8 and 6*2.5>11.5
n41=0
for k in range(6):
    for h in product(range(5),repeat=k):
        v=[0,0]
        for x in h:
            if x:v[(x-1)//2]=x%2
        assert v==[next((x%2 for x in reversed(h) if x in z),0) for z in [(1,2),(3,4)]]
        n41+=1
assert n41==3906
s41=list(product((0,1),repeat=2))
assert max(sum(out[enc[i]][j]==s[j] for i,s in enumerate(s41) for j in range(2)) for enc in product(range(2),repeat=4) for out in product(s41,repeat=2))==6
eq(1/(4*500*.1**2),1/20)
for i,j in combinations(range(4),2):
    assert i+3-j<3 and j+3-j>=3

# 第42章 积压、整数调度与复用
assert 2*8+3*9==43 and 2*8==16
assert 20*10==40+10*(13+9*F(1,3))
for a in product(range(4),repeat=4):
    for s in product(range(3),repeat=4):
        q=0
        for i in range(4):
            q=max(0,q+a[i]-s[i])
            assert q==max(sum(a[m:i+1])-sum(s[m:i+1]) for m in range(i+2))
tasks42=[(1,1,1,2),(3,4,4,8),(2,2,2,5),(2,2,2,5)]
def fits42(cost,b):return all(c<=limit for c,limit in zip(cost,b))
def solve42(b):
    dp={(0,0,0):0}
    for i,t in enumerate(tasks42):
        new=dp.copy() if i else {}
        for key,v in dp.items():
            cost=tuple(x+y for x,y in zip(key,t))
            if fits42(cost,b): new[cost]=max(new.get(cost,-1),v+t[-1])
        dp=new
    return max(dp.values(),default=-1)
for b in product(range(7),repeat=3):
    opts=[tuple(sum(i*j for i,j in zip(z,col)) for col in zip(*tasks42)) for z in product(range(2),repeat=4) if z[0]]
    assert solve42(b)==max((c[-1] for c in opts if fits42(c,b)),default=-1)
assert [solve42(b) for b in ((5,5,5),(9,5,5),(6,7,7))]==[12,12,15]
assert [sum(i+c+k<=8 for i,c in product(range(6),repeat=2)) for k in (2,4)]==[26,15]

# 第43章 留存与访问
def access43(x,l,u,d):
    if min(l,u,d)<0:raise ValueError
    if l+u==0:return x
    e=exp(-d*(l+u))
    return x*e+u/(l+u)*(1-e)
x,y=1/4,3/4
u,v=[access43(z,log(2),log(2),1) for z in (x,y)]
eq(u,7/16);eq(v,9/16)
s=(v-u)/(y-x)
eq(-log(s)*(u-s*x)/(1-s),log(2))
for l,b in product((0,.1,.5),repeat=2):
    eq(access43(.4,l,b,3),access43(access43(.4,l,b,.3),l,b,2.7))
opts43=list(product([(0,0,0),(1,7,6),(3,8,10)],[(0,0,0),(1,5,7),(3,6,10)],[(0,0,0),(1,2,4),(2,6,10)]))
assert [max((sum(z[1] for z in opt) for opt in opts43 if opt[0][2]>=9 and sum(z[0] for z in opt)<=c),default=-1) for c in range(9)]==[-1,-1,-1,8,13,15,19,19,20]

# 第44章 时间覆盖与技能选择
eq(.90-.70-.65+.60,.15)
eq(.95*.9+.05*.5,.88)
segments44=[(2,1,9),(3,1,4),(1,1,None),(2,2,8),(3,1,3),(1,3,10)]
def count44(items,th):
    return tuple(sum(d*w for d,w,z in items if (z if z is not None else unknown)>=th) for unknown in (0,10))
for th in range(11):
    assert count44(segments44,th)==count44([(1,w,z) for d,w,z in segments44 for _ in range(d)],th)
assert [count44(segments44,i) for i in (0,8,9)]==[(16,16),(9,10),(5,6)]
def cover44(m,ver):
    rows=[("ab",2,1,2,1,1),("cd",2,1,2,1,1),("abcd",3,1,1,5,2),("abc",1,1,1,1,1)][:m]
    best=999
    for k in range(1,m+1):
        for subset in combinations(rows,k):
            if set(''.join(r[0] for r in subset))!=set('abcd'):continue
            cols=list(map(sum,list(zip(*subset))[1:]))
            if max(cols)<=5 and cols[3]<=ver:best=min(best,sum(cols))
    return best
assert [cover44(*p) for p in ((3,5),(3,3),(4,3))]==[12,14,12]

# 第45章 半衰期、区间保证、合并与反馈
eq(5+4*(.46-.45)/(.46-.43),19/3)
assert round(6/log2(.8/.6),2)==14.46 and .8*2**(-6/12)<.6
def lower45(s,l,r,L):return max(0,l-L*s,r-L*(1-s))
for l,r,L in product(range(11),repeat=3):
    if L and abs(l-r)<=L:
        t=F(l-r+L,2*L)
        eq(lower45(t,l,r,L),max(0,(l+r-L)/2))
        assert all(lower45(i/10,l,r,L)>=lower45(t,l,r,L)-1e-10 for i in range(11))
eq(lower45(5/6,.95,.75,.30),.70)
for seq,p,delta in [([0,0,0,1],.25,1/16),([1,1,1,0],.75,1/16),([0,0,1,1],.25,-1/16)]:
    eq(sum((y-.5)**2-(y-p)**2 for y in seq)/4,delta)
gain45=1;gains45=[]
for t in (1,10,100):
    gain45/=abs(1+.1j*t)
    gains45.append(round(gain45,3))
assert gains45==[.995,.704,.070]
assert round((1-exp(-.1))*exp(-1.9),5)==.01423
eq((4.5-2.5)/(6.5-2.5),.5)
eq(.3*.5*.25*8,.3)

# 第46章 反向暂停、比较抽样和快慢近似
graph46={'S':'LR','L':'T','R':'T','U':'','T':''}
def suspend46(a):
    todo=[a];seen=set()
    while todo:
        b=todo.pop()
        if b not in seen:todo.extend(graph46[b]);seen.add(b)
    return seen
assert suspend46('S')==set('SLRT')
assert suspend46('R')==set('RT')
eq(log(.5),-log(2));assert 1.5+log(10)/2>log(10)>1.5+(log(10)-1.5)/2
D46=list(range(10))
est46=[]
for z in product(range(2),repeat=10):
    k=sum(z)
    est46.append((sum(a*b for a,b in zip(z,D46))/2,.2**k*.8**(10-k)))
eq(sum(y*p for y,p in est46),4.5)
eq(sum((y-4.5)**2*p for y,p in est46),sum(i*i for i in D46)*4/100)
samples=list(combinations(D46,2))
eq(sum(sum(p)/2 for p in samples)/len(samples),4.5)
eq(sum((0 in p and 1 in p) for p in samples)/len(samples),1/45)
# 线性例子取等，幂级数复算积分上界
from math import factorial
for L in (0,.1,.7):
    val=sum(L**i*.8**(i+2)/factorial(i+2) for i in range(15))
    eq(val,(exp(L*.8)-1-L*.8)/L**2 if L else .8**2/2)

# 第47章 技能学习、机会成本和恢复
def predict47(p,d,x,m,s):
    k,b,r=p
    return (d,x)[k]^(b*m)^(r*s)
samples47=list(product((0,1),repeat=3))
def correct47(p,s=0,f=0,fix=0):
    return sum((predict47(p,d,x,m,s)^(m*fix))==(x^m^s^f) for d,x,m in samples47)
pol47=[(0,0,0)]
for i in range(3):
    cand=[pol47[-1][:i]+(v,)+pol47[-1][i+1:] for v in (0,1)]
    pol47.append(max(cand,key=lambda p:correct47(p,int(i==2),0,int(i==0))))
assert [(correct47(p),correct47(p,1),correct47(p,1,1)) for p in pol47]==[(4,4,4),(4,4,4),(8,0,8),(8,8,0)]
eq(16*.25/(.3-.1-.1),40)
dur47=[]
for seq in ((3,8,7,8,9),(3,8,9,8,9),(3,8,7,8,7)):
    t=next((i for i in range(1,5) if min(seq[i-1:i+1])>=8),float('inf'))
    dur47.append(sum(t>i for i in range(5)))
assert dur47==[4,2,5] and sum(dur47)==11
assert min(n for n in range(30) if n*8>24+5*n)==9
assert all(2*n<=5 for n in (1,2)) and 3*2>5

# 第48章 时限、槽选择与循环
eq(max(1.1,.65+.6)+.25+.5,2)
eq(1.1+.6+.25+.5,2.45)
assert not ({'左'} & {'右'})
assert [-.2*5,8-.2*6,8-.2*5]==[-1,6.8,7]
assert 2*2*24*1024*128==12*(2**20)
items48=[(9,4),(5,2),(5,2)]
V48=[0]*5
for v,c in items48:
    for b in range(4,c-1,-1):
        V48[b]=max(V48[b],V48[b-c]+v)
assert V48[4]==10
eq(.6/(.6+.4*3),1/3)
eq(.6/(.6+.4*9),1/7)
def step48(old):
    v=[1]+old
    return [(q+sum(x*exp(q*x) for x in v)/sum(exp(q*x) for x in v))/2 for q in old]
q48=step48([0]*4)
assert q48==[.1]*4
eq(step48(q48)[0],.19665519871244314)
q48out=step48(q48[:2]+[0,0])
eq(q48out[0],.1775230994769459)
eq(q48out[2],.12)
for _ in range(99):
    q48=step48(q48)
    assert all(-1<=q<=1 for q in q48)

# 第49章 循环、局部发布与输出门
for a in (1,.5,.25,.125):
    k=int(1/a)
    assert abs((1-a)**k-exp(-1))<=exp(1)*a/2
eq((1-(1-sqrt(.9)))**20,.9**10)
eq(exp(-.15)*exp(-.4)*exp(-.45),exp(-1))
assert round(exp(-.5)-exp(-1),3)==.239
assert [round(-1000/(r*log(.9)),1) for r in (100,200)]==[94.9,47.5]
for a in (.25,.5,1):
    x,y=1,-1
    for k in range(8):
        x,y=x+a*(y-x),y+a*(x-y)
        eq(x-y,2*(1-2*a)**(k+1))
peaks49={}
x=y=0
for k in range(1,17):
    x,y=x/2+y/4+int(k<=5 or k>=13)/4,x/4+y/2
    peaks49[k]=max(x,y)
assert [round(peaks49[i],4) for i in (4,8,13,14)]==[.5078,.1635,.2882,.4036]
def fire49(order,missing=()):
    armed,latest,events=True,0,[]
    for k in order:
        if k<=latest: continue
        latest=k
        if peaks49[k]<=.2: armed=True
        if armed and peaks49[k]>=.4 and k not in missing:
            events.append(k)
            armed=False
    return events
assert fire49(range(1,17))==[3,14]
assert fire49(range(1,17),[3])==[4,14]
assert fire49([*range(1,8),*range(9,16),8,16])==[3,14]
assert fire49([*range(1,8),*range(13,17)])==[3]
assert [10-a-b-3 for a,b in ((5,2),(5,2),(2,5),(0,4))]==[0,0,0,3]

# 第50章 评价、预算与最早截止调度
assert 90+5>=95 and 96-2<95 and 90/94>.95
eq((99*2-98)/100,1)
assert round(.99**100,3)==.366
assert floor((80-20)/15)==4 and 5*13>60
pts50={(2,8),(4,4),(8,2),(5,6)}
def pareto50(pts):
    return {p for p in pts if not any(all(x<=y for x,y in zip(q,p)) for q in pts-{p})}
assert pareto50(pts50)==pts50-{(5,6)}
assert pareto50(pts50|{(3,3)})=={(2,8),(3,3),(8,2)}
def scale50(D):
    return min(max(F(p[i],3) for i in D) for p in pts50 if all(p[i]<=3 for i in {0,1}-D))
assert scale50({0})==scale50({1})==F(8,3) and scale50({0,1})==F(4,3)
assert round(3.6+2*1.6/7,3)==4.057 and round(5*1.4/6,3)==1.167
eq((.9*4+.1*24)/8,.75)
from heapq import heappush,heappop
def edf50(C,jobs):
    heap=[]
    for t,c in enumerate(C):
        for j,(r,d,w) in enumerate(jobs):
            if r==t: heappush(heap,(d,j,w))
        while heap and c>0:
            d,j,w=heappop(heap)
            if w>c: heappush(heap,(d,j,w-c))
            c-=min(c,w)
        if heap and heap[0][0]<=t+1: return False
    return not heap
def intervals50(C,jobs):
    return all(sum(w for r,d,w in jobs if a<=r and d<=b)<=sum(C[a:b]) for a,b in combinations(range(len(C)+1),2))
assert [edf50(C,[(r,2,5)]) for C in ((4,2,1,1),(1,1,2,4)) for r in (0,1)]==[True,False,False,False]
jobs50=[(r,d,w) for r,d in combinations(range(4),2) for w in (1,2)]
def brute50(jobs):
    valid=False
    for plan in product((-1,0,1),repeat=3):
        if all(plan[r:d].count(j)==w for j,(r,d,w) in enumerate(jobs)):
            valid=True
    return valid
assert len(jobs50)**2==144
for jobs in product(jobs50,repeat=2):
    assert edf50([1]*3,jobs)==intervals50([1]*3,jobs)==brute50(jobs)
    for C in product(range(3),repeat=3):
        assert edf50(C,jobs)==intervals50(C,jobs)

# 第51章 观察、干预与反馈
eq(.25*.2+.75*(.8-1),-.10)
eq(.25*.2+.75*.8,.65)
splits51=[(8,(25,50,25)),(4,(0,75,25)),(3,(0,0,100))]
assert all(sum(w)==100 for c,w in splits51)
assert [sum(F(c*w[i],100) for c,w in splits51) for i in range(3)]==[2,7,6]
assert [4*(1-2**(-k)) for k in (1,2,3)]==[2,3,3.5]
def match51(need,real):
    D=[[2*j for j in range(len(real)+1)]]
    for i,(lo,hi,y) in enumerate(need,1):
        row=[i*3]
        for j,(t,z) in enumerate(real,1):
            row.append(min(D[-1][j]+3,row[-1]+2,D[-1][j-1] if z==y and lo<=t<=hi else float('inf')))
        D.append(row)
    return D
need51=[(1,3,'停'),(6,8,'报')]
assert match51(need51,[(2,'停'),(3,'停'),(9,'报')])==[[0,2,4,6],[3,0,2,4],[6,3,5,7]]
assert match51(need51,[])[-1][-1]==6
assert match51(need51,[(1,'停'),(8,'报')])[-1][-1]==0
assert 1-.5**3==7/8 and .5*(1-.5**3)==7/16
assert (3*F(16,3)+12)/4==7
for n in range(1,31):
    assert 1+2*sum(1-F(k,n) for k in range(1,n))==n
assert 10*30==120+6*30 and 120+6*20-200==40
# 一次查询无法保证合取值均正确，穷举选读的位和两个可能的读出答案
for bit in (0,1):
    for answers in product((0,1),repeat=2):
        assert any(answers[pair[bit]]!=(pair[0]&pair[1]) for pair in product((0,1),repeat=2))
