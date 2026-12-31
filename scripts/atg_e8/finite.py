#!/usr/bin/env python3
"""Small exact or numerical checks of the E8 theorem mechanisms, without any video."""
import sys,math,json,itertools
from pathlib import Path
from fractions import Fraction as Q
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cost(p,q):
    return sum(-a*math.log2(b) for a,b in ((p,q),(1-p,1-q)) if a)
def kl(p,q):return cost(p,q)-cost(p,p)
def tilt(p,t):
    e=math.exp(t)
    return e*p/(1-p+e*p)

def witness():
    # Exact signed row reduction with column operations: preserve all scenarios.
    count=0
    for n in range(1,6):
        cols=[tuple(Q(int(j==i+1)-int(j==i),n+1) for i in range(n)) for j in range(n+1)]
        direction=[Q(2*j-n,n) for j in range(n+1)]
        gain=[dot(direction,v) for v in zip(*cols)]
        assert all(x==Q(2,n*(n+1)) for x in gain)
        for seq in itertools.product(range(n),repeat=n+1):
            assert any(seq[i]>=seq[i+1] for i in range(n))
            count+=1
        for j in range(n+1):
            a=[x-direction[j] for x in direction]
            assert sum(x!=0 for x in a)==n
            assert [dot(a,v) for v in zip(*cols)]==gain
    return dict(chains=5,assignments=count)
def menu(m):
    # All ternary action profiles, including the star at each history.
    # Compute ordinary gaps in eta/2 units. Wrong choices and unfavorable
    # extra star actions can only make the second constraint worse.
    c=1-math.log2(3)/2;eta=.25
    n=m*2**m
    w=(n-.5)*eta/c
    u0=1/math.log2(3)
    u1=(1+eta)/math.log2(3)
    assert abs(1-cost(u0,.75))<1.e-12 and abs(1-cost(u1,.75)-eta)<1.e-12
    profiles=list(itertools.product((-1,0,1),repeat=m+1))
    totals=survivors=0;labels=2**m+1
    # Index -1 is prediction of 0 with probability .75, 0 means baseline.
    def price(h,s):
        a=b=0.
        for j,z in enumerate(s[:-1]):
            if z:
                ok=(z==1)==bool((h>>j)&1)
                a+=0 if ok else -2*c
                b+=eta if ok else -2*c-eta
        if s[-1]:
            if not h:
                a+=w*(eta if s[-1]==1 else -2*c-eta);b-=w*c
            else:a-=c;b-=c
        return a,b
    tab=[dict((s,price(h,s)) for s in profiles) for h in range(2**m)]
    for rules in itertools.product(profiles,repeat=2**m):
        totals+=1
        f=g=0.
        for j,s in enumerate(rules):
            a,b=tab[j][s];f+=a;g+=b
        if min(f,g)>1e-10:
            labels=min(labels,len(set(rules)));survivors+=1
    assert labels==2**m and survivors==1
    return dict(m=m,policies=totals,improving=survivors,labels=labels,margin=eta*.5)
def interaction():
    # Four-cell real-logit projection with a nonzero cycle, and exact
    # conditional Jensen decomposition. No training.
    true=[.18,.81,.63,.45]; prior=[.26,.39,.54,.41]; w=[.2,.1,.3,.4]; z=[1,-1,-1,1]
    def logit(x):return math.log(x/(1-x))
    def T(lam):return [p-lam*r/a for p,r,a in zip(true,z,w)]
    def circ(l):return dot(z,[logit(p)-logit(b) for p,b in zip(T(l),prior)])
    lo=max((x-1 if r>0 else -x)*a for x,r,a in zip(true,z,w))
    hi=min((x if r>0 else 1-x)*a for x,r,a in zip(true,z,w))
    for _ in range(70):
        u=(lo+hi)/2
        if circ(u)>0:lo=u
        else:hi=u
    proj=T(u)
    div=lambda a,b:sum(r*kl(x,y) for x,y,r in zip(a,b,w))
    assert abs(circ(u))<1e-12 and abs(div(true,prior)-div(proj,prior)-div(true,proj))<1e-12
    eta=circ(0)
    dual=(u*eta)/math.log(2)-div(proj,true)
    assert abs(dual-div(true,proj))<1e-12
    # Four-step additivity fails even when every constituent cell is seen.
    H=1-cost(.125,.125)
    assert H>0 and all(abs((.125+.875)/2-.5)<1e-15 for _ in range(2))
    return dict(additive_gap=round(dual,10),logit_cycle=round(eta,10),xor=round(H,10))
def robust():
    # Complementary residuals. Every one-coordinate direction fails in one domain.
    means=[[.625,.46875],[.46875,.625]]
    for j in range(2):assert min(x[j] for x in means)<.5<max(x[j] for x in means)
    q=sum(means[0])/2
    gains=[sum(1-cost(p,q) for p in z)/2 for z in means]
    assert min(gains)>0 and abs(gains[0]-gains[1])<1e-12
    assert abs(kl(q,.5)-min(gains))<1e-12
    # step-size lower bound in nats
    checks=0
    for a in range(1,10):
        for b in range(11):
            p=a/10.;y=b/10.
            for z in (-1.,-.5,.25,1.):
                for v in (-3.,-.5,.5,3.):
                    actual=math.log(2.)*(cost(y,p)-cost(y,tilt(p,v*z)))
                    lower=v*(y-p)*z-p*(1-p)*z*z*(math.expm1(abs(v))-abs(v))
                    assert actual+1e-12>=lower
                    checks+=1
    return dict(common_gain=round(min(gains),10),step_checks=checks)
def graphs():
    def possible(k):
        return sum(all(x[i]!=x[(i+1)%5] for i in range(5)) for x in itertools.product(range(k),repeat=5))
    assert possible(1)==possible(2)==0 and possible(3)==30
    return dict(odd_cycle_colorings=[possible(k) for k in [1,2,3]])
if __name__=='__main__':
    if not __debug__:raise ValueError('enable assertions')
    obj=dict(continuous=witness(),discrete=[menu(1),menu(2)],cycle=interaction(),transfer=robust(),partial=graphs())
    Path(sys.argv[1]).write_text(json.dumps(obj,indent=2)+'\n')
    print(obj)
