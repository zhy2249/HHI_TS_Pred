"""Min-cost network for nested cross-cut capacities with an integer dual witness."""
import csv
import heapq
import itertools
import random
import sys
from pathlib import Path

def solve(data,width):
    # s -> age1 -> ... -> ageL, agej -> token -> t. Costs are negative savings.
    L=len(width)
    cap=[2**n-1 for n in width]
    active=[i for i,w in enumerate(data) if max(itertools.accumulate(w))>0]
    target=L+1+len(active)
    graph=[[] for _ in range(target+1)]
    def edge(u,v,n,c):
        graph[u].append([v,n,c,len(graph[v])])
        graph[v].append([u,0,-c,len(graph[u])-1])
    for j,n in enumerate(cap):edge(j,j+1,n,0)
    for k,i in enumerate(active,L+1):
        for j,w in enumerate(itertools.accumulate(data[i]),1):edge(j,k,cap[0]+1,-w)
        edge(k,target,1,0)
    # Fix total flow to cap[0] and allow unused capacity by a zero cost arc.
    edge(0,target,cap[0]+1,0)
    inf=10**30
    pot=[0]*len(graph)
    for u in range(target):
        for v,n,c,_ in graph[u]:
            if n:pot[v]=min(pot[v],pot[u]+c)
    flow=cost=0
    while flow<cap[0]:
        distance=[inf]*len(graph)
        path=[None]*len(graph)
        distance[0]=0
        q=[(0,0)]
        while q:
            du,u=heapq.heappop(q)
            if du!=distance[u]:continue
            for k,(v,n,c,_) in enumerate(graph[u]):
                if not n:continue
                d=c+pot[u]-pot[v]
                assert d>=0
                x=du+d
                if x<distance[v]:
                    distance[v]=x
                    path[v]=(u,k)
                    heapq.heappush(q,(x,v))
        assert distance[target]<inf
        for j,val in enumerate(distance):pot[j]+=min(val,distance[target])
        room=cap[0]-flow
        j=target
        while j:
            u,k=path[j]
            room=min(room,graph[u][k][1])
            j=u
        j=target
        while j:
            u,k=path[j]
            v,n,c,inv=graph[u][k]
            graph[u][k][1]-=room
            graph[v][inv][1]+=room
            cost+=c*room
            j=u
        flow+=room
    tau=[0]*len(data)
    for k,i in enumerate(active,L+1):
        for j,n,_,_ in graph[k]:
            if j<=L and n:tau[i]=j
    # A dual bound on *every* competing integer or fractional lifetime allocation.
    pot[0]=pot[target]  # the capacity of the first edge includes the price of total flow
    mu=[max(pot[j+1]-pot[j],0) for j in range(L)]
    dual=sum(x*y for x,y in zip(cap,mu))
    dual+=sum(max([0]+list(itertools.accumulate(a-b for a,b in zip(w,mu)))) for w in data)
    primal=sum(sum(w[:j]) for j,w in zip(tau,data))
    load=[sum(t>j for t in tau) for j in range(L)]
    assert all(a<=b for a,b in zip(load,cap))
    assert -cost==primal==dual,(pot[:5],mu,cost,primal,dual)
    return tau,load,mu,sum(map(sum,data))-primal

def exhaustive():
    rnd=random.Random(20261214)
    for _ in range(80):
        data=[[rnd.randrange(-13,18) for _ in range(3)] for t in range(5)]
        b=sorted([rnd.randrange(0,4) for i in range(3)],reverse=True)
        _,_,_,value=solve(data,b)
        exact=min(sum(sum(row[t:]) for row,t in zip(data,tau))
                  for tau in itertools.product(range(4),repeat=5)
                  if all(sum(t>j for t in tau)<2**k for j,k in enumerate(b)))
        assert value==exact

def main(folder):
    weights=[[[0]*4 for _ in range(2726)] for _ in range(2)]
    with (folder/'weights.csv').open() as f:
        for d in csv.DictReader(f):
            for i,k in enumerate(('lower24','upper24')):
                weights[i][int(d['token'])][int(d['age'])-1]=int(d[k])
    with (folder/'policies').open('w') as dest,(folder/'optimum.csv').open('w') as log:
        w=csv.writer(log,lineterminator='\n')
        w.writerow(['budget','bound','bits','load','multipliers','drop_24q15','drop_bits'])
        for label in ['8888','9876','7777','6666','5555','4444','3333']:
            width=list(map(int,label))
            for i,key in enumerate(('lower','upper')):
                tau,load,mu,loss=solve(weights[i],width)
                w.writerow([label,key,sum(width),'/'.join(map(str,load)),'/'.join(map(str,mu)),loss,loss/24/32768])
                print(label,key,load,round(loss/24/32768,2),flush=True)
                if i:print(label,*tau,file=dest)

if __name__=='__main__':
    exhaustive()
    main(Path(sys.argv[1]))
