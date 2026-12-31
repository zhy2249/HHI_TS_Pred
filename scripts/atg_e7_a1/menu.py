#!/usr/bin/env python3
"""Exact checks of the finite menu, arithmetic price, and one-bit streaming law."""
from math import log2,comb,floor,pi
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from collections import Counter
import json,sys

def binary_loss(n,u):
    # 2^(n H(u/n)). n and u are integer masses.
    return Q(n**n,u**u*(n-u)**(n-u))
def menus():
    blind=2**(3*8*16)
    bopt=0; oopt=0
    allc=[];allm=[]
    for tab in range(128):
        mval=oval=1
        for state,j in product((0,1),range(3)):
            pop=[x for x in range(8) if (tab>>x)&1==state]
            mass=len(pop)*16
            ones=sum(1+14*((x>>j)&1) for x in pop)
            oval*=binary_loss(mass,ones)
            mval*=min(Q(8**mass, a**ones*(8-a)**(mass-ones)) for a in (3,4,5))
        allm.append(mval);allc.append(oval)
    a=allm[15];m=allm[23]
    assert allc[15]==min(allc) and m==min(allm) and m<a
    assert sum(x==a for x in allm)==3
    return dict(size=128,free_best=[j for j,x in enumerate(allc) if x==min(allc)],
                menu_best=[j for j,x in enumerate(allm) if x==min(allm)],
                free=[round(log2(blind/x)/128,10) for x in [allc[15],allc[23]]],
                menu=[round(log2(blind/x)/128,10) for x in (a,m)])

def nextcounts(a,b):
    z=Counter()
    for j,x in a.items():
        for k,y in b.items():z[j+k]+=x*y
    return z
def arithmetic():
    # Distribution of number of matches (bias 5/8 in probability menu).
    hit={0:1,1:15}
    miss={0:15,1:1}
    # For majority, before noise there are 2 matches with probability 3/4
    # and 3 with probability 1/4. Integrate independent bit errors.
    two=nextcounts(hit,hit)
    triple=nextcounts(two,hit)
    minority=nextcounts(two,miss)
    ballot={j:triple[j]+3*minority[j] for j in range(4)}
    def average(N,major):
        pat=ballot if major else hit
        f={0:1}
        for _ in range(N):f=nextcounts(f,pat)
        den=sum(f.values())
        assert den==sum(pat.values())**N
        bias=3*N if major else N
        def shifts(m):
            z=5**m*3**(bias-m)
            return 3*bias+(3*N-bias)-(z.bit_length()-1)
        k=sum(count*shifts(m) for m,count in f.items())
        out=sum(count*8*((shifts(m)+16)//8) for m,count in f.items())
        return Q(k,den),Q(out,den)
    data=[]
    for N in (1,4,16,32,64,128):
        a,b=average(N,False)
        c,d=average(N,True)
        data.append([N]+[round(float(t),9) for t in (a,c,b,d,b-d)])
    assert data[-1][-1]>0
    # Canonical prefix construction for N=1 and 2.
    checks=0
    for N,major in product((1,2),(0,1)):
        D=N*(3 if major else 1)
        lens=[]
        for x in range(1<<(3*N)):
            m=sum((x>>i)&1 for i in range(3*N) if major or i%3==0)
            k=3*D+3*N-D-((5**m*3**(D-m)).bit_length()-1)
            lens.append(k)
        order=sorted(range(len(lens)),key=lens.__getitem__)
        pos=Q(0);code={}
        for x in order:
            k=lens[x]
            left=pos*2**k
            assert left.denominator==1
            code[x]=format(int(left),'0%db'%k)
            pos+=Q(1,2**k)
        assert pos<=1
        for x in order:
            stream=code[x]+"101001011"
            match=[y for y in order if stream.startswith(code[y])]
            assert match==[x] and stream[len(code[x]):]=="101001011"
            checks+=1
    return dict(average=data,short_decodes=checks)

def branching():
    # Exact transition of the signed bias and correlation L1 norm over all
    # 16 two-input truth tables, no assumptions on the update rules.
    arr=[(0,0,1)]
    pairs={(1,0)}  # bias and W scaled by 2^t
    for t in range(1,10):
        new=set()
        for m,w in pairs:
            for f in product((-1,1),repeat=4):
                # h(s,x) = a + b*s + c*x + d*s*x, coefficients scaled by 4
                a=sum(f);b=f[2]+f[3]-f[0]-f[1]
                c=f[1]+f[3]-f[0]-f[2]
                d=f[0]+f[3]-f[1]-f[2]
                unit=1<<(t-1)
                m1=a*unit+b*m
                w1=abs(b)*w+abs(c*unit+d*m)
                assert m1%2==w1%2==0
                new.add((m1//2,w1//2))
        pairs=new
        N=1<<t
        assert all(3*w<=4*N and 3*(w+abs(m))<=5*N for m,w in pairs)
        arr.append((t,max(w for m,w in pairs)/N,len(pairs)))
    return arr

def noise():
    h=lambda x: -sum(q*log2(q) for q in [x,1-x] if q>0)
    def f(p,r):
        lo,hi=0.,.5
        for _ in range(60):
            u=(lo+hi)/2
            if h(u)<1-r:lo=u
            else:hi=u
        return 1-h(p+(1-2*p)*(lo+hi)/2)
    # Two-stage discrete marginal increments. Compare with all
    # nonincreasing allocations on the SAME rate grid. No codec data used.
    def score(j,r):return f((.12,.03)[j],r)*(1,1.7)[j]-(.45,.8)[j]*r
    vals=[[score(j,x/64) for x in range(65)] for j in range(2)]
    best=max((vals[0][i]+vals[1][j],i,j) for i in range(65) for j in range(i+1))
    select=[]
    for k in range(1,65):
        a=vals[0][k]-vals[0][k-1];b=vals[1][k]-vals[1][k-1]
        select.append(max((0.,0),(a,1),(a+b,2)))
    assert all(y[1]<=x[1] for x,y in zip(select,select[1:]))
    assert abs(sum(a for a,j in select)-best[0])<1e-11
    return dict(full_B=round(5*f(.25,1.),9),rate_tenth_B=round(5*f(.25,.1),9),
                price=[round(best[0],9),best[1],best[2]],grid=64)

if __name__=="__main__":
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    ans=dict(menu=menus(),integer=arithmetic(),branching=branching(),noise=noise())
    print(ans)
    Path(sys.argv[1]).write_text(json.dumps(ans,indent=2)+"\n",encoding="utf8")
