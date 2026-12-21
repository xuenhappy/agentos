"""认识论卷首的独立检验。只核算注明的有限模型。"""
from fractions import Fraction as F
from itertools import product
from math import isclose, log, log2, exp, sqrt, pi, sin, cos

def chapter01():
    # 旧址、湿面、换机身。复算五种策略，不用表格均值作输入。
    costs = [[0]*5 for _ in range(2)]
    for old, wet, changed in product((0, 1), repeat=3):
        risk = wet ^ changed
        for i, probe in enumerate((old, wet, 1, 0, changed or wet)):
            costs[changed][i] += F(probe + 4*risk*(1-probe), 4)
    assert costs == [[1.5,.5,1,2,.5],[1.5,2.5,1,2,1]]
    assert [16*n-120-80 for n in (10,199)] == [-40,2984]
    for history, end in [([1]+[0]*9,.039), ([1]*10,.651)]:
        z = 0
        for bit in history:
            z = .9*z+.1*bit
        assert round(z,3) == end

chapter01()

def chapter02():
    # 穷举一次择优及独立复测。只记录最高一次会高估可交付质量。
    coins = list(product((0,100), repeat=4))
    assert sum(max(x,y) for x,y,_,_ in coins) == 75*len(coins)
    assert sum(u if x>=y else v for x,y,u,v in coins) == 50*len(coins)
    old, new = (90,81,72,60), (80,81,80,60)
    good = lambda v, q: {i for i,x in enumerate(v) if x>=q}
    assert good(old,80)<good(new,80) and sum(old)>sum(new)
    for a,b in product(product(range(3), repeat=2), repeat=2):
        assert all(good(a,q)<=good(b,q) for q in range(3)) == all(x<=y for x,y in zip(a,b))
    assert sum(w*(x-y) for w,x,y in zip([1,1,7,1],[72,74,61,93],[60,70,65,85])) == -4

chapter02()

def chapter03():
    edges = ('sc','cm','ms','cr','rp','pr','rc')
    assert [sum((i in S) != (j in S) for i,j in edges) for S in ('scmr','scmrp')] == [2,0]
    assert sum([4,12,37,17,5]) == 75
    assert next(n for n in range(1,20) if n*12>28+5*n)==5
    # 遍历三态系统的全部单输入转移。比较原像判据和二态模型存在性。
    p = [0,0,1]
    for f in product(range(3),repeat=3):
        realizable = any(all(p[f[x]]==g[p[x]] for x in range(3))
                         for g in product(range(2),repeat=2))
        assert realizable == (p[f[0]]==p[f[1]])
    s = F(2,5)
    for n,t in [(1,412),(10,520)]:
        a = (n + (10-n)*s)/10
        assert (4*s+a)/5 == F(t,1000)
    assert F(1,5) + (F(52,100)-F(1,5))*F(4,5)**2 == F(4048,10000)

chapter03()

def chapter04():
    assert [4+max(x,8)+30+5+20 for x in (12,1)] == [71,67]
    edges = [(0,1,8),(0,2,7),(1,3,3),(2,3,2),(3,4,9)]
    cuts = [(1,)+s+(0,) for s in product((0,1),repeat=3)]
    assert min(sum(c for i,j,c in edges if a[i]>a[j]) for a in cuts)==5
    assert sorted(sum(c for i,j,c in [(0,1,8),(2,3,8),(1,3,1)] if a[i]!=a[j])
                  for a in product((0,1), repeat=4) if sum(a)==2 and a[0]) == [1,16,17]
    assert max(k for k in range(26) if k*4+k*(k-1)<=100) == 8
    for v,lam in [([1,1,1],0),([1,0,-1],1),([1,-2,1],3)]:
        x,y,z = v
        assert [x-y,2*y-x-z,z-y]==[lam*i for i in v]
    assert min(range(1,101),key=lambda m: F((m-1)**2,4)+F(4,m))==2
    # 不可拆分计划能插入，但破坏足端最大相邻间隔。
    assert not set(range(2,5)) & {0,1,6,7}
    assert 8-2>4 and 10-8<=4

chapter04()

def chapter05():
    assert 365*24*3600*1000 == 31536000000
    assert all(isclose(cos(2*pi*2*k/10),cos(2*pi*12*k/10),abs_tol=1e-12) for k in range(30))
    assert [t for t in range(9) if t-1>=0 and t+2<8] == [1,2,3,4,5]
    # 候选动作的后继集合。出口已封闭，驶上桥后不能保持两拍。
    moves = {'fork': [{'bridge'},{'wait'}], 'bridge': [{'exit'}], 'wait': [{'wait'}]}
    safe = set(moves)
    keep = lambda S: {x for x in moves if any(A<=S for A in moves[x])}
    assert keep(safe)=={'fork','wait'}
    assert [a for a in moves['fork'] if a<=keep(safe)] == [{'wait'}]
    assert [u for u in range(3) if all(0<=8+u+d+1<=10 for d in (-1,1))]==[0]

chapter05()

def chapter06():
    from collections import deque
    for L, bound in zip((.8,1,1.2),(.0446,.1,.2596)):
        e = 0
        for _ in range(10):
            e = L*e+.01
        assert round(e,4)==bound
    # 队列对照含并列峰值在内的直接枚举，比较时刻和值。
    for a in product((-1,0,1),repeat=6):
        for m in range(1,7):
            q = deque()
            for k,x in enumerate(a):
                while q and q[0]<=k-m:
                    q.popleft()
                while q and abs(a[q[-1]])<=abs(x):
                    q.pop()
                q.append(k)
                assert q[0]==max(range(max(0,k-m+1),k+1),key=lambda i:(abs(a[i]),i))

chapter06()

def chapter07():
    for n in range(31):
        t = n/17
        assert isclose((1+.55*cos(t))*cos(8*t),cos(8*t)+.275*(cos(9*t)+cos(7*t)),abs_tol=1e-12)
    loss = lambda a: 5*(3*(1-a)**2+(1+a)**2)/4
    assert loss(1)==5 and loss(.5)==min(loss(i/20) for i in range(-20,21))==3.75
    p = F(1,10)
    assert [100*(p-p*q) for q in [F(9,10),p]] == [1,9]
    t=2.25
    assert isclose(.18*t+.21*sin(2*pi*t)+.05*sin(16*pi*t),.615)
    assert isclose(.18*t+.13*cos(2*pi*t)+.05*cos(16*pi*t),.455)

chapter07()

def chapter08():
    from itertools import combinations
    c = 1+sum(q*log(q) for q in [.85,.05,.05,.05])/log(4)
    assert [round(c*w,4) for w in (1,.75,.25)] == [.5762,.4322,.1441]
    assert round(.8*.72*sqrt(2*.75*.25/16),3)==.088
    assert F(8,10)*F(8,16)*F(9,10)*F(8,10)==F(288,1000)
    # 遍历中期各技能位置的全部安排，独立核验最少换位数。
    it = set(range(10))
    def moves(a,b,c):
        return 10-len(set(a)&set(range(7)))-len(set(b)&{7,8})-int(9 in c)
    assert min(moves(a,b,c) for a in combinations(it,3)
               for b in combinations(it-set(a),4)
               for c in combinations(it-set(a)-set(b),2)) == 4

chapter08()

def chapter09():
    from itertools import permutations
    nodes = range(3)
    for flags in product((0,1),repeat=9):
        def edge(i,j):
            return flags[3*i+j]
        has = any(all(edge(i,assign[i]) for i in nodes) for assign in permutations(nodes))
        for u in product((0,1), repeat=3):
            if sum(u)>sum(any(edge(i,j) and u[i] for i in nodes) for j in nodes):
                assert not has
                break
        else:
            assert has
    def cost(authority):
        graph = [[(1,2),(2,1),(4,9)], [(3,3)], [(4,8)]+[(3,1)]*authority, [(4,2)], []]
        def walk(i):
            if i==4:
                return 0
            return min(c+walk(j) for j,c in graph[i])
        return walk(0)
    assert (cost(False),cost(True)) == (7,4)
    assert (9+9*5,9*8+4)==(54,76)

chapter09()

def chapter10():
    machines = [{i:{'check':'c',**({'drain':target} if i=='c' else {})} for i in 'pcs'}
                for target in 'sc']
    a,b = machines
    r = {(i,i) for i in 'pcs'}
    for expected in [{('p','p'),('s','s')},set()]:
        r = {(x,y) for x,y in r if a[x].keys()==b[y].keys() and
             all((a[x][u],b[y][u]) in r for u in a[x])}
        assert r==expected
    assert round(sqrt(.5**2+.2**2),3)==.539
    assert F(6,100)+F(3,10)*F(1,10)==F(9,100)

chapter10()

def chapter11():
    from collections import Counter
    a = Counter((i+j,i) for i,j in product([0,1],repeat=2))
    assert sum(min(a[n,0],a[n,1]) for n in range(3))==1
    assert sum(v*log2(sum(a[n,i] for i in (0,1))/v)/4 for (n,_),v in a.items())==.5
    assert F(3,2)*4==6 and F(6,7)>F(4,5)
    assert [F(20,50),F(5,50)]==[F(2,5),F(1,10)]
    assert F(1,2)*F(1,2)==F(25,100)
    assert 6-F(7,10)*8+F(3,10)*4==F(8,5)
    # 每个可行子集都能在 {0,1} 方格找到见证。
    def feasible(K):
        return any(all((x>=1,x<=0,y>=1,x+y<=1)[i] for i in K)
                   for x,y in product([0,1],repeat=2))
    for seq,answer in [([1,0,2,3],{0,2,3}),([2,3,1,0],{0,1})]:
        K = set(seq)
        for i in seq:
            if not feasible(K-{i}):
                K.remove(i)
        assert K==answer and all(feasible(K-{i}) for i in K)

chapter11()

def chapter12():
    from math import comb
    assert sum((2<=i<7)+(4<=i<7) for i in range(8))==8
    assert [800-(q+300+200+100) for q in [150,240]]==[50,-40]
    mass = [F(comb(40,k)*9**(40-k),10**40) for k in range(41)]
    assert sum(mass)==1 and sum(p*(180-30*k) for k,p in enumerate(mass))==60
    assert round(float(sum(mass[:6])),3)==.794
    assert [3*p/(1+2*p) for p in [F(1,5),F(1,2)]]==[F(3,7),F(3,4)]
    assert [8+.5+h/2 for h in [2,4]]==[9.5,10.5]

chapter12()

def chapter13():
    # 从输出轨迹枚举最粗等价类，独立于按后继类号迭代的方法。
    assert [len({tuple(int(x+j>=3) for j in range(n)) for x in range(4)})
            for n in range(1,5)]==[2,3,4,4]
    assert round(7*log(2)/log(8/7),2)==36.34
    assert [round(.96*2**(-7/h),4) for h in [35,42]]==[.8357,.8553]
    assert [round(h*log2(4/3),2) for h in (3,60,365)]==[1.25,24.90,151.49]
    assert F(1,1)/(F(1,30)+F(1,2))==1.875
    # 各时刻分母 2，初测全过。补齐每个可能缺测，与一次扫描的上下界比较。
    for tail in product((0,1,2,None),repeat=3):
        rows = (2,)+tail
        unknown = hit = 4
        fail = False
        for i,k in enumerate(rows):
            if k is None:
                unknown = min(unknown,i)
            else:
                if 2*k<=rows[0]:
                    hit = min(hit,i)
                fail |= 5*k<8
        inds, through = set(),set()
        for r in product(*[range(3) if k is None else [k] for k in rows]):
            inds.add(next((i for i,x in enumerate(r) if x/2<=.5),4))
            through.add(min(r)/2>=.8)
        assert (min(inds),max(inds))==(min(hit,unknown),hit)
        assert through==({False} if fail else {True} if unknown==4 else {True,False})
    def first(vals):
        k0,n0 = vals[0]
        if not k0:
            return None
        return next((i for i,(k,n) in enumerate(vals) if 2*k*n0<=k0*n),len(vals))
    assert first([(8,10),(5,20)])==1 and first([(0,7)]) is None

chapter13()

def chapter14():
    assert [5+.5*4+2*sum(k)/5 for k in [[4,3,2,1,0],[4,0,0,0,0]]]==[11,8.6]
    assert (80*8+20*13)/90==10 and 80*8/80==8
    assert next(i for i in range(500) if 5*i>1800+.5*i)==401
    # 每项为出发格、到达格、原价和新价。
    old=[1,2,1,8]
    new=old[:]
    for a,b,c,d in [(3,0,4,4),(3,1,2,1)]:
        new[a]-=c
        new[b]+=c
        new[b]+=d-c
    assert new==[5,3,1,2] and sum(new)==11
    assert max(a for a in range(30) if 64+4+a+3+4<80)==4

chapter14()

def chapter15():
    for deadline, expected in [(4,[6,7]),(3,[])]:
        assert [n for n in range(1,25) if 6/n<=1 and
                max(2*min(j,n)/n for j in range(1,deadline+1))>1]==expected
    scores = [20,82,74,29,31,28,26,23]
    assert next(j for j,s in enumerate(scores,1) if s>=80)==2
    assert next(j for j in range(5,9) if max(scores[j-3:j])<=30)==8
    assert 2*.75+8*.95==9.1
    assert F(360-120,100)==F(12,5)
    assert F(9-6-5+4,10)==F(1,5)
    # 同一份旧答卷，枚举所有十二题通过的新版组合。
    from itertools import combinations
    previous=set(range(8))
    assert {(len(set(x)-previous), len(previous-set(x))) for x in combinations(range(20),12)}=={
        (4+j,j) for j in range(9)}

chapter15()

def chapter16():
    import cmath
    q=sqrt(.75)
    clip=lambda x:max(0,min(1,x))
    for i,j in product(range(21),range(-60,61)):
        z,s=i/20,j/20
        half=lambda x:clip(q*x+.4*s/(1+q))
        assert isclose(half(half(z)),clip(.75*z+.4*s),abs_tol=1e-12)
    for k in [-1,0,.1,.25,.5,.99,1,1.2,2]:
        mod=max(abs((1+a*cmath.sqrt(1-4*k))/2) for a in [-1,1])
        assert (mod<1-1e-10)==(0<k<1)
    assert all((sum(x)>=4)==all(x) for x in product((0,1),repeat=4))
    assert set.intersection(*(set(range(i,j)) for i,j in ((0,8),(2,9),(5,8),(6,10))))=={6,7}
    assert [sum([24,22,18,16])/(7+1+i) for i in (0,12)]==[10,4]

chapter16()

def chapter17():
    from fractions import Fraction as Q
    assert [t for t in (1000,1006) if 998<=t<=1002]==[1000]
    assert sum(992<=t<=1008 for t in (1000,1006))==2
    assert 1-Q(1,10)*Q(1,5)==Q(98,100)
    assert 2/(Q(1,10)*Q(8,10)*30)==Q(5,6)
    assert sum([2,2,3,4,2,1])==14 and sum([2,2,1,2,2,1])+2==12
    assert Q(20**2,2)==2*10**2
    assert min((2*(10-x)**2+x*x,x) for x in range(11))==(67,7)
    assert 140+67>200 and 140+2*67==274<400

chapter17()

def chapter18():
    from itertools import product
    from fractions import Fraction as Q
    row=(((0,0),(1,1)), ((1,2),(0,1)), ((0,2),(0,2)))
    def scan(p, limit, rows=row):
        seen={}
        for i,(x,u) in enumerate(product(range(3),range(2)),1):
            if i>limit or rows[x][u] is None: return '未知',i
            b,y=rows[x][u]
            if not 0<=y<3: return '未知',i
            if seen.setdefault((p[x],u),(b,p[y]))!=(b,p[y]):return '反例',i
        return '通过',6
    count=0
    for p in product(range(3),repeat=3):
        answer=all((b,p[z])==(d,p[w]) for x,y in product(range(3),repeat=2)
              if p[x]==p[y] for (b,z),(d,w) in zip(row[x],row[y]))
        assert (scan(p,6)[0]=='通过')==answer
        count+=answer
    assert count==6 and scan([0,0,1],6)==('反例',3)
    for item in (None,(1,3),('超时',2)):
        assert scan(range(3),6,(*row[:2],((0,2),item)))[0]==('未知' if item!=('超时',2) else '通过')
    assert scan(range(3),5)==('未知',6)
    bound=[Q(0)]
    for k in range(5): bound.append(Q(9,10)*bound[-1]+Q(1,50))
    assert bound[4]==Q('0.06878')<Q('.08')<bound[5]==Q('0.081902')
    assert min(i for i in range(10) if 10*i>35+3*i)==6
    assert (7*6-43)==Q(3,4)*(7*8-43)-Q(43,4)==-1
    assert max((3*a+2*b+2*c+5*b*c,(a,b,c)) for a,b,c in product(range(2),repeat=3) if a+b+c<=2)==(9,(0,1,1))

chapter18()

def chapter19():
    import math
    assert 8*2-2*5==6<5*2<8*2
    assert (12-4+1-2+1,5+4-1+2)==(8,10)
    def slow(seq):
        w=0
        for g in seq: w=(w+g)/2
        return w
    assert slow([1,0])==slow([0,.5])==.25 and slow([1]*4)==15/16
    assert [6*m-4*(10-m)-36 for m in [7,8]]==[-6,4]
    assert round(-sum(p*math.log2(p) for p in [.9,.1]),3)==.469
    assert 6/10 < .7 < 8/10
    live=False
    streak=0
    switch=[]
    for i,x in enumerate([72,81,80,62,42,51,41,40],1):
        streak=streak+1 if (x<45 if live else x>75) else 0
        if streak==2:
            switch.append(i)
            live,streak=not live,0
    assert switch==[3,8] and math.isclose(.8*.1+2*.01,.1)

chapter19()
