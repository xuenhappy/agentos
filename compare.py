"""Finite, auditable witnesses for chapters 9 and 10. No external dependencies."""
from collections import deque
from heapq import heappush,heappop
from itertools import count
from math import isfinite,fsum
import json

def assign(required, capabilities):
    """One pending post per body. Find an augmenting path for each post."""
    goals=tuple(sorted(set(required)))
    options={p:sorted(b for b,v in capabilities.items() if p in v) for p in goals}
    taken={}
    def place(p,seen):
        for b in options[p]:
            if b in seen:continue
            seen.add(b)
            if b not in taken or place(taken[b],seen):
                taken[b]=p
                return True
        return False
    for p in goals:
        if not place(p,set()):return None
    return {p:b for b,p in taken.items()}

EDITS=[('single','roles',2,None),('roles','split',3,None),('split','paired',2,None),
       ('single','paired',9,None),('single','clock',1,None),('clock','paired',8,None),
       ('clock','split',1,'transfer')]

def route(edges,start,end,permits=()):
    graph={}
    for a,b,cost,permission in edges:
        if not isfinite(cost) or cost<0: raise ValueError('need nonnegative finite costs')
        if permission is None or permission in permits:
            graph.setdefault(a,[]).append((b,cost))
    order=count()
    best={start:0};parent={}
    queue=[(0,next(order),start)]
    while queue:
        d,_,a=heappop(queue)
        if d!=best[a]:continue
        if a==end:
            path=[end]
            while path[-1]!=start:path.append(parent[path[-1]])
            return d,path[::-1]
        for b,c in graph.get(a,()):
            score=d+c
            if score<best.get(b,float('inf')):
                best[b]=score;parent[b]=a
                heappush(queue,(score,next(order),b))
    return None

def audit_machine(machine):
    labels,moves=machine
    if set(moves)-set(labels):raise ValueError('unlabelled source')
    for row in moves.values():
        for v in row.values():
            if v not in labels: raise ValueError('unlabelled target')

def distinguish(left,right,x,y):
    """Finite deterministic labelled systems. None means all words agree on this projection."""
    for machine in (left,right):audit_machine(machine)
    (la,ma),(lb,mb)=left,right
    first=(x,y);todo=deque([first]);via={first:None}
    def history(pair):
        word=[]
        while pair!=first:
            pair,action=via[pair];word.append(action)
        return word[::-1]
    if la[x]!=lb[y]:return []
    while todo:
        p=todo.popleft()
        x,y=p
        a,b=ma.get(x,{}),mb.get(y,{})
        if a.keys()!=b.keys(): return history(p)+[min(a.keys()^b.keys())]
        for action in sorted(a):
            q=(a[action],b[action])
            if la[q[0]]!=lb[q[1]]:return history(p)+[action]
            if q not in via:
                via[q]=p,action
                todo.append(q)
    return None

def bisim(left,right):
    """Greatest strong bisimulation. Edges are sets of (action,target) tuples."""
    (la,ma),(lb,mb)=left,right
    for labels,moves in (left,right):
        if set(moves)-set(labels) or any(v not in labels for row in moves.values() for _,v in row):
            raise ValueError('dangling state')
    rel={(x,y) for x in la for y in lb if la[x]==lb[y]}
    sizes=[len(rel)]
    while True:
        new=set()
        for x,y in rel:
            l,r=ma.get(x,()),mb.get(y,())
            if (all(any(a==b and (u,v) in rel for b,v in r) for a,u in l) and
                all(any(b==a and (u,v) in rel for a,u in l) for b,v in r)):
                new.add((x,y))
        if new==rel:return new,sizes
        rel=new;sizes.append(len(new))

def weighted(scores,weights):
    if set(scores)!=set(weights) or any(not 0<=x<=1 for x in weights.values()):
        raise ValueError('incompatible weights')
    if abs(fsum(weights.values())-1)>1e-10:raise ValueError('weights must sum to one')
    if any(x is not None and not 0<=x<=1 for x in scores.values()):raise ValueError('invalid score')
    if any(x is None and weights[k]>0 for k,x in scores.items()):return None
    return fsum(weights[k]*x for k,x in scores.items() if x is not None)

def versioned(forget):
    labels={0:'pending',1:'current',2:'stale'}
    moves={0:{'inspect':1},1:{'release':2 if forget else 1,'inspect':1},2:{'inspect':1}}
    return labels,moves

def as_relation(m):
    labels,moves=m
    return labels,{k:set(v.items()) for k,v in moves.items()}

def demo():
    m=versioned(True);n=versioned(False)
    rel,sizes=bisim(as_relation(m),as_relation(n))
    return dict(no_permit=route(EDITS,'single','paired'),permit=route(EDITS,'single','paired',{'transfer'}),
        assignment=assign(['seal','wheel'],{'A':{'wheel'},'B':{'seal'}}),
        witness=distinguish(m,n,0,0),sizes=sizes,survivors=sorted(rel))
if __name__=='__main__': print(json.dumps(demo(),indent=2))
