#!/usr/bin/env python3
"""Independent finite tests of S8, weighted GF(2) ranks and stopped paths."""
import sys,itertools,json
from math import comb, log2
from fractions import Fraction as F
from pathlib import Path
from verify import rank

def rectangle():
    profiles=[((1,2,3),(3,2,1)),((1,8,8),(20,2,1)),((2,3,7),(9,6,4))]
    seen=[]
    for a,b in profiles:
        opt=[10**6]*4
        for rows in itertools.product(range(8),repeat=3):
            dim=len(rank(rows)).bit_length()-1
            loss=sum(a[i]*b[j] for i in range(3) for j in range(3)
                if ((rows[i]>>j)&1)!=(i==j))
            for k in range(dim,4):
                opt[k]=min(opt[k],loss)
        weights=sorted([x*y for x,y in zip(a,b)],reverse=True)
        assert opt==[sum(weights[m:]) for m in range(4)]
        seen.append(opt)
    return seen

def stopped(n,k,M):
    """All legal words are equally likely. Q is the exact modulo counter."""
    words=list(itertools.combinations(range(n),k))
    q={}
    for t in range(n):
        for r in range(M):
            num=den=0
            for j in range(r,min(k,t)+1,M):
                den+=comb(t,j)*comb(n-t,k-j)
                if k>j:num+=comb(t,j)*comb(n-t-1,k-j-1)
            q[t,r]=F(num,den) if den else F(1,2)
    future={(n,r,0):F(1) for r in range(M)}
    for t in reversed(range(n)):
        for r in range(M):
            for c in range(n-t+1):
                future[t,r,c]=(1-q[t,r])*future.get((t+1,r,c),0)+q[t,r]*future.get((t+1,(r+1)%M,c-1),0)
    through=0
    terms=[]
    for pos in words:
        j=0; pr=F(1); good=True
        for t in range(n+1):
            if future.get((t,j%M,k-j),0)<=F(1,2):good=False
            if t<n:
                y=int(t in pos)
                pr*=q[t,j%M] if y else 1-q[t,j%M]
                j+=y
        assert pr>0
        terms.append(-log2(pr*len(words)))
        through+=good
    R=sum(terms)/len(words)
    keep=max(sum(sorted((comb(t,j)*comb(n-t,k-j) for j in range(min(t,k)+1)),reverse=True)[M:]) for t in range(n+1))
    assert keep<=len(words)-through
    assert 1-through/len(words)<=R+1e-10
    return [n,k,M,len(words),keep,len(words)-through,round(R,9)]

if __name__=="__main__":
    if not __debug__:raise RuntimeError("Assertions must be enabled.")
    d=dict(mod2=rectangle(),stopped=[stopped(8,4,m) for m in range(1,6)]+[stopped(12,3,m) for m in range(1,5)])
    Path(sys.argv[1]).write_text(json.dumps(d,indent=2)+"\n")
    print(d)
