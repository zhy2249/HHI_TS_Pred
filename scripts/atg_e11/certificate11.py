"""Finite selection and coverage tests, without any encoder or video dependency."""
from itertools import permutations,product
from fractions import Fraction as F
from math import log2,inf
import collections
def compressed(rows,d):
    # DQ margins are ticks, each tick is 1/32768 bit. Slopes 0..2 give exact breakpoints in half ticks.
    assert d in (1,2)
    N=len(rows);m=N*d
    K=D=0;events=collections.Counter()
    for a in rows:
        j=min(a,key=lambda i:(a[i],i))
        D+=a[j];K+=j
        while True:
            crossings=[(2*(a[i]-a[j])//(j-i),i)for i in a if i<j]
            if not crossings:break
            p,n=min(crossings)
            assert p>0
            events[p]+=n-j
            j=n
    def quote(cost,k,l,r):
        optimum=inf if k==0 else (0 if k>=m else log2((m-k)/k))
        beta=max(l,min(r,optimum))
        if beta==inf:
            assert k==0
            return cost/32768.,beta
        return cost/32768.+beta*k+m*log2(1+2**(-beta)),beta
    best=(inf,inf);start=0
    for u,slope in sorted(events.items()):
        assert slope<0
        best=min(best,quote(D,K,start/65536,u/65536))
        D-=slope*u/2;K+=slope;start=u
    best=min(best,quote(D,K,start/65536,inf))
    val,b=best
    if b==inf:
        paid=sum(a[0]for a in rows)/32768
    else:
        paid=sum(min(c/32768+b*k for k,c in a.items())for a in rows)+m*log2(1+2**(-b))
    assert abs(val-paid)<1e-6
    return b,m-val,len(events)
def exhaustive(rows,d):
    m=d*len(rows)
    def obj(p):
        k=sum(p);v=sum(t[j]for t,j in zip(rows,p))/32768
        if k*2>=m:return v+m
        if not k:return v
        return v-k*log2(k/m)-(m-k)*log2((m-k)/m)
    return m-min(obj(z)for z in product(*rows))
def coverage(freq):
    n=3
    def f(S):return sum(v for k,v in enumerate(freq,1)if k&S)
    u=[max(f(S)for S in range(8)if S.bit_count()==i)for i in range(4)]
    allrows=[]
    for order in permutations(range(n)):
        prefix=[f(sum(1<<b for b in order[:j]))for j in range(4)]
        allrows.append(tuple(x-y for x,y in zip(u,prefix)))
    # Vertex recursion for the worst threshold.
    best={0:0}
    for s in range(1,8):
        best[s]=max(u[s.bit_count()]-f(s),min(best[s^(1<<j)]for j in range(n)if s&(1<<j)))
    assert best[7]==min(map(max,allrows))
    for r in allrows:
        assert max(r)==max((a*r[1]+(5-a)*r[2])/5-min((a*t[1]+(5-a)*t[2])/5 for t in allrows) for a in range(6))
    return u,allrows
def audit():
    n0=n1=0
    for f in product(range(3),repeat=7):
        if sum(f):coverage(f);n0+=1
    u,a=coverage([0,2,3,2,3,0,0]);assert u==[0,6,10,10]
    assert min(map(max,a))==1
    both=min(max(x+2*y for x,y in zip(p,q))for p,q in product(a,repeat=2))
    assert F(both,30)==F(1,15)
    for d in (1,2):
        tests=[{i:c for i,c in enumerate(t)if c>=0}for t in product([-1,0,1,16384,32768],repeat=d+1)if min(t)==0 or 0 in t]
        for rows in product(tests,repeat=2):
            b,s,_=compressed(rows,d)
            assert abs(s-exhaustive(rows,d))<1e-10
            n1+=1
    # Exactly equivalent order test in the multiplicative probability domain.
    mixtures=[max((q**(2-i)*(1-q)**(2+i))/2**i for q in [F(1,2),F(1,4),F(1,8)])for i in range(3)]
    assert mixtures[2]>mixtures[0]>mixtures[1] and mixtures[0]==F(1,16)
    return dict(cover=n0,charge=n1,one='1/10',joint='1/15')
if __name__=='__main__':print(audit())

