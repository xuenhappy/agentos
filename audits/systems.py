"""对照 2.6 版第 132–158 章的独立数值复验。使用标准库，直接运行。"""
from math import *
from fractions import Fraction as Q
from itertools import product, combinations
from collections import Counter
def near(x,y,tol=1e-9):
    assert abs(x-y)<=tol,(x,y,tol)

# 第 132 章
from heapq import heappush,heappop
def route132(lam,closed,start='S'):
    H=[(0,start)];dist={start:0}
    arcs=[('SA',2),('SB',3),('AG',2+2*lam),('BG',3),('AB',2)]
    while H:
        d,v=heappop(H)
        if d!=dist[v]:continue
        if v=='G':return d
        for edge,w in arcs:
            if edge in closed or edge[0]!=v:continue
            t=edge[1]
            if d+w<dist.get(t,inf):
                dist[t]=d+w;heappush(H,(d+w,t))
    return inf
assert [route132(k,()) for k in range(3)]==[4,6,6]
assert route132(0,['AG'],'A')==5 and route132(0,['AG','BG'])==inf
for m in range(7):
    outcomes={tuple(bool(mask&(1<<i)) for i in range(m)) for mask in range(2**m)}
    assert len(outcomes)==2**m
near(.75*.2+.25*.8,.35);near(.25*.2+.75*.8,.65)

# 第 133 章
obs=['A!A','ABA','ABB']
def split133(ix):
    return len({tuple(row[j] for j in ix) for row in obs})==len(obs)
assert [ix for r in range(3) for ix in combinations(range(3),r) if split133(ix)]==[(1,2)]
for g,y in [(.6,.098656),(1.2,.745960)]:
    x=.02
    for i in range(8):x=min(1,.04+g*x)
    near(x,y,6e-7)
assert 6*12-9*4-48==-12 and Q(40,40+90*4)==Q(1,10)
near(.84/12,.07);near(.77/7,.11)

# 第 134 章
for x,d in enumerate([.35,.1,.35,.6,.6]):
    near(.6-.5*max(0,1-abs(x-1)/2),d)
def V134(x,z):return .5*(x-3)**2+2*(z-.2-.1*x)**2
near(V134(2.22,.40),.305168);near(V134(2.1,.25),.4562)
near(V134(2.1,.1+1.2*5/44),.465,.0005)
near(.5/.5+.4/.5**2,2.6)
assert [4-2+1,3-1-1+2,1+1]==[3,3,2]

# 第 135 章
def V135(x):
    a,b=1-abs(x)/2,1-abs(x-1)/2
    F=(.2*a+.8*b)/(a+b)
    return ((x-.82)**2+.13**2+max(0,1-F-.3)**2)/2
near(V135(0),.38965)
near(1/(1+.08+1/36),.9027,.00005)
for h in [1e-6,1e-7]:
    near((V135(0)-V135(h))/h,.88,1e-6)
    near((V135(-h)-V135(0))/h,.84,1e-6)
    near((V135(-h)-V135(h))/(2*h),.86,1e-6)
assert not (12+.5<8.5+4)

# 第 136 章
# 共同延迟与仅邻机延迟
for a in [.125,.25,.5,.8]:
    for x,y in product([.1,.2,.35],repeat=2):
        xp,yp=.3,.4
        q1=x+a*(1-x-yp)+y+a*(1-y-xp)
        near(1-q1,(1-a)*(1-x-y)-a*(1-xp-yp))
        q2=x+y+2*a*(1-xp-yp)
        near(1-q2,1-x-y-2*a*(1-xp-yp))
near((.8-.4)**2/2,.08);near(.2/.25,.8)
assert max(abs(.5-v) for v in (.2,.8))>=.3
a,b=set(range(1,4))|set(range(6,8)),set(range(3,7))
assert [10-len(a|b),len(a&b),len(a)+len(b)]==[3,2,9]
assert 4-10*Q(2,5)==0

# 第 137 章
state=[0.,0.,0.]
for k in range(1,31):
    u=int(k<=3)
    for j,tau in enumerate((1,5,25)):
        state[j]+=(u-state[j])*(1-exp(-1/tau));u=state[j]
    rows={1:[.6321,.1146,.0045],3:[.9502,.3774,.0284],5:[.1286,.3282,.0531],10:[.0009,.1276,.0785],20:[0,.0173,.0680],30:[0,.0023,.0477]}
    if k in rows:
        for x,t in zip(state,rows[k]):near(x,t,.00005)
near(prod(tanh(.5/t) for t in [1,5,25]),.00092,.000005)
assert 20*19*2-4*5*4*2-4*3==588
assert sum((Q(2*x+y,3))**2 for x,y in product((-1,1),repeat=2))/4==Q(5,9)

# 第 138 章
# 逐拍展开网络，等待或传递一拍
def chain138(b1,b2):
    A={'甲'}
    for k in range(1,10):
        if '丙' in A:return k
        A=A|{v for u,v,b in [('甲','乙',b1),('乙','丙',b2)] if u in A and b<=k<b+2}
    return inf
assert chain138(5,2)==inf and chain138(2,5)==6
for r,n in [(.5,4),(.9,22)]:assert r**n<=.1<r**(n-1)
for L,out in [([(0,3),(6,10)],(3,0,0,7)), ([(0,7),(3,10)],(0,4,4,14)), ([(0,5),(4,8),(9,10)],(1,1,1,10))]:
    a=[sum(i<=k<j for i,j in L) for k in range(10)]
    assert (a.count(0),sum(x>1 for x in a),sum(max(x-1,0) for x in a),sum(a))==out
for d,v in [(1,-.4),(.1,.005)]:near(-d*d/2+.1*d,v)

# 第 139 章
# 从最高优先级开始试到各段的可用时间
def slot139(c,b,hp):
    return next(r for r in range(1,2001) if r>=c+b+sum(ceil(r/t)*s for s,t in hp))
hp=[(40,250),(180,500)]
assert [slot139(c,0,hp) for c in (300,380,440)]==[820,900,960]
assert [slot139(180,b,hp[:1]) for b in [0,140,170]]==[220,400,430]
a=[100]*999+[1100];assert sum(a)==101*1000 and a[989]==100
v=1.;d=[]
for t in [1.08,1.15,1.15,1.15,1.2,1.2]:
    y=min(1.2,v+min(.08,.15-sum(d[-3:]),.5*(1.4-v)))
    d.append(abs(y-v));v=y;near(v,t)
assert 200*50+5*1000==15000 and 4*64*65//2==8320

# 第 140 章
for t,y in [(10,.0774),(100,.00955)]:
    tp=t*log(t)/(t-1)
    near(exp(-tp),y,.00005)
    near((exp(-tp/t)-exp(-tp))/(t-1),exp(-tp))
near((exp(-.5)-exp(-5))/9,.0666,.00005)
near((-11+sqrt(117))/20,-.00917,.000005)
near(log(1/.2)-log(1.2/.4),log(5/3))
assert 2**4<factorial(4)<=2**5 and 83-85-90+96==4

# 第 141 章
near(.02*.6/(1-.6),.03)
def prob141(t):return 1/(1+exp(-t))
near(1000*prob141(-2)+10*prob141(1),126.5,.05)
def int141(m):
    return sum((-1)**i*comb(3,i)*Q(1,m+i+1) for i in range(4))
assert int141(10)/int141(9)==Q(10,14)
assert sum([1,Q(1,3)])/2==Q(2,3)
assert (Q(7,10)/4,Q(17,10)/4)==(Q(175,1000),Q(425,1000))

# 第 142 章
for T,expected in [(.5,.018),(1,.127)]:
    p=-expm1(-exp(-2/T));near(p,expected,.0005)
    near(log(-log1p(-p)),-2/T)
near((.2-1)**2+4*.2**2,.8)
assert sum([2,4,30,8,3,3])==50 and 90/(50-20)==3
for m in [1,8,128]:
    for j in range(m):
        near(cos(2*pi*j+j/m),cos(j/m))
assert [x-y for x,y in zip([16,14,24,22],[10,10,16,16])]==[6,4,8,6]

# 第 143 章
# 组合容量、三元组导数及分块读出
assert (10000+100)*64*4+50000*8*4==4185600
def loss143(a,p,n):return max(0,10+(a-p)**2-(a-n)**2)
for L in [(0.,1.,2.),(2.,2.,2.)]:
    a,p,n=L
    for j,t in enumerate([2*(n-p),2*(p-a),2*(a-n)]):
        X=list(L);X[j]+=1e-5;Y=list(L);Y[j]-=1e-5
        near((loss143(*X)-loss143(*Y))/2e-5,t)
for i in [1,2]:
    s=[log(6),log(3),0]
    x=[1,0,1]
    D=N=0
    for block in [range(i),range(i,3)]:
        m=max(s[k] for k in block)
        D+=exp(m-max(s))*sum(exp(s[k]-m) for k in block)
        N+=exp(m-max(s))*sum(exp(s[k]-m)*x[k] for k in block)
    near(N/D,.7)
assert abs(1+2*(-1-sqrt(.125)))>1

# 第 144 章
X=[1,4,1,4,5,2,4,1,2,1,1,1,.5]
start=next(k for k in range(1,len(X)) if min(X[k-1:k+1])>3)
stop=next(k for k in range(start+3,len(X)) if max(X[k-2:k+1])<1.5)
assert [start-1,start,stop-2,stop]==[3,4,9,11]
a,b=1,0
for _ in range(1000):a,b=.99*(a+b),.01*a
near(1-a-b,.094,.0005)
near(.9+.8+.7-.6,1.8)
near(.1*(1-.8**5),.0672,.00005)
near(log(5)/.4,4,.03)
near((1+1.2+.4)/2.5,1.04)

# 第 145 章
# 离散与精确更新的长期方差
for h in [1,.1,.01]:
    v=.5
    near(exp(-2*h)*v+.5*(1-exp(-2*h)),v)
    w=.5/(1-h/2);near((1-h)**2*w+h,w)
u=.2
for t in [.3,.4,.5,.6,.7,.75,.775,.7875]:
    u+=min(.1,.5*(.8-u));near(u,t)
def lru145(prefetch):
    c=[];num=[0,0]
    for x in 'ABACADAB':
        for j,y in enumerate([x]+(['B'] if prefetch and x=='A' else [])):
            if y in c and j:continue
            if y in c:c.remove(y)
            else:num[j]+=1
            c=(c+[y])[-2:]
    return num
assert lru145(False)==[5,0] and lru145(True)==[4,3]

# 第 146 章
# 有向槽、延迟缓存、链路、衰减反馈、复用收益、训练分配与联合稳定性
assert 16**2*64*32*4==2*1024**2 and 16384*4*256==16*1024**2
near(40*256/1e8*1e6,102.4)
near(16384*4*1000/(20000*32),102.4)
near(2*(exp(-log(2))-exp(-2*log(2))),.5)
assert (1+32*.08)*2-2**3+1>0
assert 2*.1<1*.5 and (1+2*.5)*2-2**3+1+1*.5<0
near(60/log(2)-40,46.56,.005)
near(20*.8*600*(.003-.0007)-.015*600-9,4.08)
near(.03/.046,.652,.0005)
assert 8*(1024+1024)*18==288*1024
def step146(A,v):
    return tuple(sum(x*y for x,y in zip(row,v)) for row in A)
A1,A2=((0,2),(0,0)),((0,0),(2,0));v=(0,1)
assert step146(A1,step146(A1,v))==step146(A2,step146(A2,v))==(0,0)
assert step146(A2,step146(A1,v))==(0,4)

# 第 147 章
# 两种遮挡条件，误差持续门限，时限与换控制器的代价
for p in (0,Q(1,4),1):
    near((p+1-p)/2,.5)
err = [.7,1,4,1,.8,1.1,3.6,4.2,4.6,2.5,1.6,.8]
assert [j for j in range(2,len(err)) if min(err[j-2:j+1])>3]==[8]
assert sum([3,5,2,2,2])==14 and 14-1>12>14-3
def stop147(d):return 0+2*d+2**2/(2*2)
assert stop147(.25)<2<stop147(.75)
assert min(9,11,8,5,10)==min(9,22,8,5,10)==5
# 中间点没有非负线性权重支持
assert Q(1,3)<Q(3,5)
assert [(x,y) for x,y in [(1,5),(3,4),(5,1)] if x<=3 and y<=4]==[(3,4)]

# 第 148 章
# 坐标旋转、三拍积分、输入滑移后的穷举、样本方差、时限
assert (2-1,-(4-2))==(1,-2)
for seq,val in [([1,0,0],.128),([1,1,1],.488)]:
    a=0
    for x in seq:a=.8*a+.2*x
    near(a,val)
def mpc148(x):
    return [round((x+i-1)**2+(x+i+j-1)**2+.1*(i*i+j*j),5) if x+i+j<=2 else None for i,j in product(range(2),repeat=2)]
assert mpc148(0)==[2,1.1,.1,1.2] and mpc148(.6)==[.32,.62,.82,None]
near(sum((r-.2)**2 for r in [.1]*4+[.6])/4,.05)
for wait,predict,expected in [(.9,.5,2.30),(.9,.25,2.05),(.25,.5,1.65)]:
    near(.2+predict+.4+.2+.1+wait,expected)

# 第 149 章
# 十节点完全图、四候选、两练习配比、收缩界、控制根与容量
assert 10+3*comb(10,2)==145
assert list(map(sum,[(9,0,0),(1,7,1),(2,1,5),(3,2,1)]))==[9,9,8,6]
for p,m in [(.25,.2),(.75,.4)]:near((1-p)*.1+p*.5,m)
near(.75**8,.10011291504,1e-10)
for k in (.1,.25,.3,.99,1,1.2):
    radius=max(abs((1+s*(1-4*k)**.5)/2) for s in [-1,1])
    if k==1:near(radius,1)
    else:assert (radius<1)==(0<k<1)
assert 84+7>88 and 84+7-16+12==87
assert max(9*i+5*j+5*k for i,j,k in product([0,1],repeat=3) if 3*i+2*j+2*k<=4)==10
assert 6*10-60==0 and 6*11-60==6

# 第 150 章
# 切换图数值、三拍充分和两拍不够、归一化、守卫、恢复期限
def step150(a,b,j):return (a/2+b,b/2) if j%2==0 else (a/2,b/2+a)
a,b=0,1
for j,y in enumerate([1,1.11803,1.34629,1.625,1.96154,2.36779,2.85818,3.45013,4.16467]):
    near(hypot(a,b),y,.000005)
    a,b=step150(a,b,j)
a,b=0,1
for j in [0,0,1,1]:a,b=step150(a,b,j)
assert a==.25 and b==17/16 and (1+2*3)/8<1
p=.8*.1+.2*.6
near(4*p/(1-p+4*p),.5)
for x,target in [(.6,.58),(.8,.62)]:
    near(.8*.4+.4*.3+.2*.1+x*.2,target)
near(1+9*exp(-.5*(2*log(9))),2)
assert [.5970,.5999,.6010]==[x/10000 for x in [5970,5999,6010]]
assert [1 if x-10>=6000 else -1 if x+10<6000 else 0 for x in [5970,5999,6010]]==[-1,0,1]

# 第 151 章
# 目录核对，恢复率区间，二因素交互与累计复验次数
n=100;p=.96;z=1.96
a=n+z*z;b=-2*n*p-z*z;c=n*p*p
assert [round((-b+s*sqrt(b*b-4*a*c))/(2*a),3) for s in (-1,1)]==[.902,.984]
A={7,9};B={7,12}
assert (A&B,A-B,B-A)==({7},{9},{12}) and 2*len(A&B)==2
near((6-2)/40/50,.002)
assert 2-5-6+8==-1 and sum(range(1,7))==21

# 第 152 章
# 迁移度、联合通过边界、位置误差、技能成本，另以排列穷举核对路线
near((.8+.75+.4+.25)/4,.55)
for offset,count in [(0,8),(2,2)]:
    failed=[{offset*i,offset*i+1} for i in range(4)]
    assert len(set(range(10))-set.union(*failed))==count
assert hypot(1,.6)+.20<1.4<hypot(1,.6)+.25 and hypot(1.6,.6)-.25>1.4
assert 3000+10000+100*20==15000 and 12*.25==3
from itertools import permutations
costs=[]
for route in permutations([(0,1,3),(0,2,2),(0,3,4),(3,4,5)]):
    have=cost=0
    for req,gain,c in route:
        if req&have!=req:break
        have|=gain
        cost+=c
        if have==7:costs.append(cost);break
assert min(costs)==9

# 第 153 章
# 联合概率、重复证据、费用分解和恢复时间下界
near((120-33)/120,.725)
near(.8**2/(.8**2+.2**2),16/17)
near(.98**10,.8171,.00005);near(.98**50,.3642,.00005)
assert Q(90,100)*Q(72,90)==Q(72,100)
near(.5*2+.5*10,6);near(.4*(22-110),-35.2)
near((140+60)/30,6.67,.005)
near(6/960,.00625)
assert (174+18+8,22-18)==(200,4)

# 第 154 章
# 漂移、技能、阶跃，按二项分布枚举检验校正后的均值及波动
assert sum(j-(j-1) for j in range(1,7))==6
assert 90/18==5 and 38/19==2
near(1-exp(-2),.865,.0005)
p=.9
dist=[(k/(100*p),comb(10,k)*p**k*(1-p)**(10-k)) for k in range(11)]
near(sum(x*q for x,q in dist),.1)
near(sqrt(sum((x-.1)**2*q for x,q in dist)),.0105,.00005)
near(.1**.1,.794,.0005)
assert .99**299<=.05<.99**298

# 第 155 章
# 时间包络，能量范围和可见度；失配端点不能用开集距离代替
assert 1280+30>=1300 and 1100+8>=1110-7
near(1-31/50,.38)
assert .304<1-32/46<.38<.4<1-30/54<.445
for dt,v in [(.5,.68),(1,.58)]:
    near(.8-.02-.4*dt/2,v)
for y0,y1 in product([.65,.70,.80],repeat=2):
    s=(y0-y1+.4*.5)/.8
    assert 0<=s<=.5
    near(max(y0-.02-.4*s,y1-.02-.4*(.5-s)),(y0+y1-.4*.5)/2-.02)

# 第 156 章
# 可达闭包，双前提依赖环；时延和费用为两项代价
def close156(S):
    paths=[({'A','C'},'B'),({'B'},'A')]
    while True:
        nxt=S|{b for req,b in paths if req<=S}
        if nxt==S:return S
        S=nxt
assert close156({'A'})=={'A'} and close156({'A','C'})=={'A','B','C'}
pts=[(20,6),(40,3),(60,2),(55,5)]
assert [x for x in pts if not any(x!=y and x[0]>=y[0] and x[1]>=y[1] for y in pts)]==pts[:3]
assert sum([2,18,12,8,10])==50
assert [ceil(3000/(100-fee-cost)) for fee,cost in [(10,60),(20,60),(20,50)]]==[100,150,100]
near(.3*.9*.9*.95,.231,.0005)
near(.75**4,.316,.0005)

# 第 157 章
for n,loss in [(8,0),(6,6)]:assert 30+n==6+4*n+loss
assert 30*(3-5*0.2)==60 and 3-5*0.6==0
# 枚举两载体所有前缀，独立复核动态规划表
fees=[(1,4),(5,1),(1,4)]
def pathfee(xs):
    return sum(fees[t][j]+3*(i!=j) for t,(i,j) in enumerate(zip((0,)+xs,xs)))
for t,row in enumerate([(1,7),(6,5),(7,9)],1):
    assert tuple(min(pathfee(xs+(j,)) for xs in product(range(2),repeat=t-1)) for j in [0,1])==row
assert pathfee((0,1,0))==9

# 第 158 章
xprev=x=1
for y in [-.2,-1.4,-1.16,.52,1.912,1.288,-1.0064,-2.552,-1.34432,1.71808,3.331264,1.269568]:
    xprev,x=x,x-1.2*xprev
    near(x,y)
assert [round(100*exp(-4/t),1) for t in [4,1]]==[36.8,1.8]
# 检查首批经历先入缓存还是日终计算
def waiting(counts):
    a=b=peak=0
    for k,n in enumerate(counts):
        peak=max(peak,b+n)
        b=max(0,b+n-4)
        a=max(a,b)
        assert b==max(sum(i-4 for i in counts[s:k+1]) for s in range(k+2))
    return a,b,peak
assert waiting([6]*5+[0]*3)==(10,0,14)
assert waiting([6]*3+[0,6,6,0,0])==(6,0,10)
assert [round(1/(1+exp(-z*log(3))),2) for z in [1,-1]]==[.75,.25]
assert min(m for m in range(9) if 2/(4+m)<=.35)==2
assert [i for i,(c,d,p) in enumerate([(1,1,6),(3,6,2),(5,7,4),(4,5,3)]) if c<=3 and p<=3]==[1]
assert (10-1-2)+(2+1+1)==12+1-2

# 附录 I
def cup_temp(height):
    return sum((u and .25 or .75)*.5*(height if w else 1-height)*(20+4*u+2*v+8*w)
               for u,v,w in product([0,1],repeat=3))
assert cup_temp(.75)==28 and cup_temp(0)==22
assert round(hypot(.2,.5),3)==.539
near(13+1078*sin(radians(.5)),22.41,.005)
assert .30<.35-.025<.35+.025<.40

# 附录 J
assert 2*list(product(range(8),range(2),range(3),range(3))).index((1,1,2,1))==68
for E,r in zip([9,28,32],[0,.8,1]):
    near(max(0,min(1,1-(30-E)/10)),r)
for v,p in [([3,5,8],69),([8,5,3],39)]: assert sum(x*w for x,w in zip(v,[1,2,7]))==p
for d,y,z in [(.2,.0856,.0315),(4,.7782,.2863)]:
    a=.9*(1-exp(-d/2))
    near(a,y,.00005);near(a/exp(1),z,.00005)
near(-2*log(1-.5/.9),1.622,.0005)

# 附录 K
near(.24-.003*100,-.06)
assert ceil(Q(20,1)/Q(9,10))==23
for v,y in [(100,1),(110,.2),(120,1.8),(100+50/6,1/6)]:
    near(((28+.2*v-50)/2)**2+.2*((v-100)/10)**2,y)
for m,p,n,r,g,c,y in [(.2,.1,.1,.1,.1,.9,.12),(.6,.5,.4,.4,.5,.8,.46),(.9,1,.6,.8,1,.9,.81)]:
    near(.2*(m+p+r+g)+.1*(n+1-c),y)
assert [x+v/2 for x in [300,380] for v in [60,220]]==[330,410,410,490]

# 附录 L
assert [(2000-400-320+15,2000-400-280-15)]==[(1295,1305)]
trace=[0]*8+[4,4,-4,-4]+[0]*8
near(sqrt(sum(x*x for x in trace)/20),1.789,.0005)
labels=[1,1,1,1,0,1,1,0,0,0]
for probs,y in [([.8]*5+[.4]*5,.2),([.6]*10,.24)]:
    near(sum((s-p)**2 for s,p in zip(labels,probs))/10,y)
for loss,y in [([10,20,20,10],150),([5,10,18,8],97),([2,5,10,6],53)]:
    assert sum(p*q for p,q in zip(loss,[3,3,2,2]))==y
near(.24-.09-.10+.08,.13)
# 机械狗补位，分开检验几何和交付时间
assert sum(max(0,1-(abs(x-2)+abs(y-1))/2) for x,y in product([1,2,3],[0,1,2]))==3
for X,z,V in [(1,.25,.78125),(1.1,.25,.68625),(1,.35,.71125)]:
    near(((X-2)**2+(1-z)**2)/2,V)
go=max(12,18)+6+6+max(12,14)+12+4+16+4+12+8+10
assert go==110
for D,slow,fast in [(1000,2140,1290),(400,1540,1090)]:
    assert go+D+50+800+180==slow and go+max(D,800)+180==fast and slow-fast==50+min(D,800)
for U,heights in [(500,[]),(530,[]),(550,[600]),(660,[600,800])]:
    assert [h for h in [600,800] if all(440<=h+z<=2*(U-20) for z in [260,350,440])]==heights

# 附录 M
for vals,err in [([100,100,100,100,80],-20),([100,110,90,90,100],0)]:
    assert sum(y-x for x,y in zip(vals,vals[1:]))==err
near(1-1.25-.8+1,-.05)
err=-1
for y in [1.4,-1.96,2.744,-3.8416]:
    err*=1-3*.8;near(err,y)
near(.08+.1+.05,.23)
near(.05+2*.12+3*.30,1.19)
g=Q(82-34,100-40);b=34-g*40
assert (100-b)/g==Q(245,2)
for t,u in [(55,45.6),(85,70.4)]: near(abs(t*g+b-u),.4)

# 附录 N
assert (2*(3000000-500000))//2000000==2
obs=list(zip([.2,.4,.8,1],[.3,.5,.7,.9]))
near(1-sum(abs(p-q) for p,q in obs)/4,.9)
assert sum((p>=.75)==(q>=.75) for p,q in obs)==3
scores=[.8,.9,.75,.6]
near(sum(scores)/4,.7625)
near(sum(scores[:3])/6+.6/2,.7083,.00005)
near(prod(scores)**.25,.7545,.00005)

# 附录 O
import struct
prefix=struct.pack('<4sHHIIQQQQIHBBQ',b'AOSE',1,0,64,12,9,4,31,27,2,5,7,1,35000)
frame=prefix+struct.pack('<QI',308,0)
assert len(prefix)==64 and len(frame)==76
assert frame[:8].hex()=='414f534501000000'
assert int.from_bytes(frame[8:12],'big')==1073741824
assert struct.unpack_from('<QQ',frame,32)==(31,27)
assert frame[64:].hex()=='340100000000000000000000'
assert 12-3-4==5
# 首次成功将版本加一，原提案重放先查标识；检验受理端代次。
v=7; results={}
def put(epoch,writer,proposal,base):
    global v
    if epoch!=writer:return 'closed'
    if proposal in results:return results[proposal]
    if base!=v:return 'stale'
    v+=1;results[proposal]=v
    return v
assert [put(*call) for call in [(1,1,'a',7),(1,1,'b',7),(2,1,'c',8),(2,2,'a',7),(2,2,'c',8)]]==[8,'stale','closed',8,9]
assert list(results)==['a','c']

# 附录 P
best=0
for a,b,c in product([0,1],repeat=3):
    if 1+4*a+2*(b+c)<=5 and 1+3*a+2*(b+c)<=5:best=max(best,2+8*a+5*(b+c))
assert best==12
a=y=0
for k,s in enumerate([0]*3+[1]*6+[0]*12):
    a=s+(a-s)*exp(-.5/(1 if s>a else 4))
    y+=min(.1,max(-.1,.6*s+.4*a-y))
    vals={3:(.3935,.1),8:(.9502,.6),9:(.8386,.5),12:(.5763,.2305),20:(.2120,.0848)}
    if k in vals: assert (round(a,4),round(y,4))==vals[k]
assert 90+10*14+2*30==290 and 9*(16-30*Q(1,5))==90
# 九十天逐日回放和事先剔除争议样本的反事实
def daily_replay(early=False):
    p=[Q(1,2)]*2
    loss=[]
    count=[]
    for d in range(1,91):
        actual=int(d%2 and d!=9)
        loss.append((p[d%2]-actual)**2)
        if d in [31,38,45,59,70,90]:
            rows=[i for i in range(1,d+1) if not (i==9 and (early or d>=45))]
            batch=[[i for i in rows if i%7 and i%2==r] for r in [0,1]]
            pair=[Q(1+sum(1 for i in b if i%2 and i!=9),2+len(b)) for b in batch]
            if d==38:
                if not early:assert pair==[Q(1,19),Q(16,18)]
                continue
            if d==70:
                assert [len(t) for t in batch]==[30,29]
                assert (Q(1,31)-1)**2==Q(900,961)
                continue
            p=pair
            count.append(len(rows))
    assert p==[Q(1,41),Q(39,40)]
    if not early:assert sum(count)==222
    return loss
loss=daily_replay()
near(sum(loss)/90,.08849729,5e-9)
near((sum(loss)-loss[8])/89,.08668265,5e-9)
alt=daily_replay(True)
assert sum(x!=y for x,y in zip(loss,alt))==7
near((sum(alt)-alt[8])/89,.08580328,5e-9)
