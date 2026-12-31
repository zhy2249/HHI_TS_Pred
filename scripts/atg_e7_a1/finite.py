#!/usr/bin/env python3
"""Exact small-instance audits for dynamic flags, parities and quantizers."""
from itertools import product
from fractions import Fraction as Q
from collections import Counter
from math import prod,log2
from functools import lru_cache
from pathlib import Path
import json,sys

def parity(x):return x.bit_count()&1
def dim(S):return len(S).bit_length()-1
def pprod(xs):return prod(c**c for c in Counter(xs).values())
def power_mi(a,b):
    # 2^(N I(a;b)) on uniform finite populations.
    return Q(len(a)**len(a)*pprod(zip(a,b)),pprod(a)*pprod(b))
def pcost(a,b):
    # 2^(N H(b|a)).
    return Q(pprod(a),pprod(zip(a,b)))

def basis(W):
    s={0};res=[]
    for a in sorted(W):
        if a not in s:
            res.append(a)
            s|={a^x for x in s}
    return res
@lru_cache(None)
def spaces(n,m=None):
    spaces={frozenset((0,))}
    for j in range(n if m is None else m):
        new=set()
        for W in spaces:
            if dim(W)==j:
                for a in range(1,1<<n):
                    if a not in W:new.add(W.union(x^a for x in W))
        spaces.update(new)
    return sorted(spaces,key=lambda w:(len(w),sorted(w)))
def linear(W,n):
    b=basis(W)
    return tuple(sum(parity(a&v)<<i for i,a in enumerate(b)) for v in range(1<<n))
def lagrange_flags(n,s):
    # Construct exact upper hull of defect versus dimension with rational
    # breakpoints expressed as 2^(6*2^n*theta); denominators divide 6.
    assert n<=3
    sub=spaces(n)
    d={w:power_mi(s,linear(w,n)) for w in sub}
    E=sub[0]
    flags=[]
    prev=Q(1<<(6*(1<<n)))
    while E!=sub[-1]:
        growth=lambda u:(d[u]/d[E])**(6//(dim(u)-dim(E)))
        U=max((w for w in sub if E<w),key=lambda u:(growth(u),dim(u)))
        change=growth(U)
        assert prev>=change>=1
        if prev>change:flags.append((prev,change,E))
        prev=change
        E=U
    if prev>1:flags.append((prev,Q(1),E))
    for w in sub:
        integral=prod((hi/lo)**dim(w&e) for hi,lo,e in flags)
        assert integral>=d[w]**6
        if w==sub[-1]:assert integral==d[w]**6
    # Conditional entropy controlling fresh probe use (last bit).
    if n:
        high=1<<(n-1)
        measured=sum(s[i]!=s[i+high] for i in range(high))
        x=prod((hi/lo) for hi,lo,e in flags if any(v&high for v in e))
        assert x<=2**(12*measured)
    return flags

def flags():
    diag=0; transitions=0
    for n in (1,2,3):
        # n-th arrival is the high bit.
        for old in product((0,1),repeat=1<<(n-1)):
            previous=lagrange_flags(n-1,old)
            for op in product((0,1),repeat=4):
                now=tuple(op[2*y+x] for x in (0,1) for y in old)
                current=lagrange_flags(n,now)
                for a,b,V in previous:
                    for c,d,W in current:
                        if min(a*a,c)>max(b*b,d):  # equalize 6*2^n in the log scale
                            assert {x%len(old) for x in W}<=V
                            transitions+=1
                diag+=1
    # Every three-bit history map, not just width-two recursively reachable ones.
    for s in product((0,1),repeat=8):lagrange_flags(3,s)
    return dict(transition_pairs=diag,positive_common_intervals=transitions,all_maps=256)

def canonic(n,k):
    def nextone(s,r):
        if len(s)==n:
            yield s
        else:
            for i in range(min(r+1,k)):
                yield from nextone(s+(i,),max(r,i+1))
    yield from nextone((0,),1)

def rawgap():
    vals=[]
    for m in (1,2):
        y=[tuple(parity(x&v) for x in range(8)) for v in range(1,8)]
        best=0; cnt=0
        for s in canonic(8,1<<m):
            cnt+=1
            score=prod(power_mi(s,b) for b in y)
            assert score<=2**(8*((1<<m)-1))
            best=max(best,score)
        assert best==2**(8*((1<<m)-1))
        vals.append(dict(read_bits=3,memory_bits=m,partitions=cnt,total_gain=log2(best)/8))
    return vals

def masked():
    # K=3, d=2, m=2; enumerate every binary subspace including mixed directions.
    K=3;d=2;n=K+2*d;N=1<<n
    y=tuple((x&7)^(7*parity(((x>>3)&3)&((x>>5)&3))) for x in range(N))
    bits=[tuple(v>>i&1 for v in y) for i in range(K)]
    best_single=0;best_joint=0
    for W in spaces(n,2):
        s=linear(W,n)
        best_single=max(best_single,prod(power_mi(s,b) for b in bits))
        best_joint=max(best_joint,power_mi(s,y))
    flat=(tuple((x&3) for x in range(N)),tuple((x&1)+2*((x>>3)&1) for x in range(N)))
    assert best_single==max(prod(power_mi(s,b) for b in bits) for s in flat)
    assert best_joint==2**(N*2)
    f=tuple(j&3 for j in y)
    assert prod(power_mi(f,b) for b in bits)==best_joint
    return dict(rank_at_most_2=len(spaces(n,2)),separate_affine=round(log2(best_single)/N,10),
                joint_affine=2,separate_nonlinear=2,joint_nonlinear=2)

def ordered():
    # Inputs in each group are sorted oldest first, with state labels 0,1.
    # Basic laws are deterministic and all rows have equal mass.
    T=3;N=1<<(T+1)
    obs=[tuple(x>>t&1 for x in range(N)) for t in range(T+1)]
    def tr(action,x,s):return (action>>(2*x+s))&1
    def step(action,u,s):return tuple(tr(action,x,z) for x,z in zip(u,s))
    full=list(range(16))
    monotone=[0,8,12,14,15] # constant, AND, replacement, OR, constant
    def check(law,reads):
        init=obs[0];ws=[init]
        for t,target in enumerate(law,1):
            ws.append(step(target,obs[t],ws[-1]))
        def optimal(allow):
            paths={init:Q(1)}
            for t in range(1,T+1):
                group={}
                available=allow if reads[t-1] else ([0,5,10,15] if allow==full else [0,10,15])
                for s,p in paths.items():
                    for action in available:
                        after=step(action,obs[t],s)
                        score=p*pcost(after,ws[t])
                        if after not in group or score<group[after]:group[after]=score
                paths=group
            return min(paths.values())
        a,b=optimal(full),optimal(monotone)
        assert a==b
        return round(log2(a)/N,9)
    exact={}
    for law in product((8,14),repeat=3):
        for mask in product((0,1),repeat=3):
            res=check(law,mask)
            if law==(8,14,8):exact["".join(map(str,mask))]=res
    # I4: every affine summary of the final history of at most m dimensions.
    affine=[]
    for law in product((8,14),repeat=3):
        z=obs[0]
        for i,op in enumerate(law,1):z=step(op,obs[i],z)
        for m in (0,1,2,3,4):
            best=min(pcost(linear(W,T+1),z) for W in spaces(T+1,m))
            recent=tuple(x>>(T+1-m) for x in range(N))
            assert pcost(recent,z)==best
            if law==(8,14,8):affine.append(round(log2(best)/N,9))
    return dict(plans=64,affine_cases=40,alternating_mask=exact,affine_last_cost=affine)

def residual_cuts():
    # All pairs of thresholds at stage 4 and 5 projected to stage 3.
    cases=0
    for b in range(1,16):
        for c in range(1,32):
            patterns=set()
            for u in range(8):
                patterns.add(tuple(((u+8*(p%2))>=b,(u+8*p)>=c) for p in range(4)))
            assert len(patterns)==1+len({b%8,c%8}-{0})
            cases+=1
    return cases

def price():
    # Macro interval test with a short suffix. Every prefix point in every
    # allocated subinterval must identify its own symbol and offset.
    w=(256,320,410,500);v=510; maps=instances=0
    for k in product(range(5),repeat=4):
        if sum(Q(width,1<<n) for width,n in zip(w,k))>v:continue
        table={};pos=Q(0)
        for j in sorted(range(4),key=k.__getitem__):
            a=pos*(1<<k[j])
            assert a.denominator==1
            table[j]=int(a);pos+=Q(w[j],1<<k[j])
        maps+=1
        for j in range(4):
            for offset in range(w[j]):
                z=(table[j]+offset)<<(max(k)-k[j])
                found=[(i,(z>>(max(k)-k[i]))-a) for i,a in table.items()
                       if 0<=(z>>(max(k)-k[i]))-a<w[i]]
                assert found==[(j,offset)]
                instances+=1
    # K3: complete two-symbol packet, bit strings, arithmetic termination.
    code=("0","10","110","111")
    likelihood=(9,3,3,1)
    assert sum(Q(1,2**len(a)) for a in code)==1
    length=sum(len(a)*x for a,x in zip(code,likelihood))
    optimum=min(sum(x*y for x,y in zip(k,likelihood)) for k in product(range(4),repeat=4)
                if sum(2**(3-a) for a in k)<=8)
    assert length==optimum==27
    for a in product(range(4),repeat=4):
        bitstream=''.join(code[i] for i in a)
        data=iter(bitstream);read=[]
        for _ in range(4):
            if next(data)=="0":read.append(0)
            elif next(data)=="0":read.append(1)
            else:read.append(2+int(next(data)))
        assert tuple(read)==a and not list(data)
    shifts={0:1}
    for k in range(32):
        dist=Counter()
        for x,n in shifts.items():
            for c,q in zip(code,likelihood):dist[x+len(c)]+=n*q
        shifts=dist
    def bytes_out(shift):return 8*((shift+7+9)//8)
    expected=Q(sum((bytes_out(64)-bytes_out(k))*v for k,v in shifts.items()),16**32)
    assert expected>=3
    return dict(feasible=maps,points=instances,code_sequences=256,integer_pairs=round(float(expected),9))

def main():
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    results=dict(dynamic=flags(),gap=rawgap(),masked=masked(),triggers=ordered(),
        cuts=residual_cuts(),prices=price())
    print(results)
    Path(sys.argv[1]).write_text(json.dumps(results,indent=2)+"\n",encoding='utf-8')
if __name__=="__main__":main()
