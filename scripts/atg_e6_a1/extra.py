#!/usr/bin/env python3
"""Cross-check the support law and the closed-width action. No video data."""
import sys, json
from pathlib import Path
from math import comb as _comb,log2,fsum
from functools import lru_cache
comb=lru_cache(maxsize=None)(_comb)
from itertools import product
from collections import defaultdict
from verify import best_state,binary
from trace_check import RENORM

def term(a,b):
    if a==0 or a==b:return 0.
    return a*log2(a/b)
def support(n,k,M,forward):
    # count weights are integers (number of legal full paths).
    N=comb(n,k)
    costs=[]
    for t in (range(n) if forward else range(1,n+1)):
        bins=defaultdict(list)
        for j in range(max(0,t-(n-k)),min(t,k)+1):
            count=comb(t,j)*comb(n-t,k-j)
            one=(comb(t,j)*comb(n-t-1,k-j-1) if j<k else 0) if forward else (
                comb(t-1,j-1)*comb(n-t,k-j) if j else 0)
            bins[j%M].append((count,one))
        for group in bins.values():
            if len(group)<2:continue
            den=sum(a for a,_ in group);num=sum(b for _,b in group)
            for count,one in group:
                u=one/count
                costs.append((count/N)*(term(u,num/den)+term((count-one)/count,(den-num)/den)))
    return fsum(costs)

def count_checks():
    exact=[]
    for n in (4,5,6):
        for k in range(1,n//2+1):
            words=[binary(x,n) for x in range(1<<n) if x.bit_count()==k]
            l=best_state(words,(1,)*(n-1))
            a=log2(l)/len(words)-log2(len(words))
            b=support(n,k,2,True)
            assert -1e-9<a<=b+1e-9
            exact.append([n,k,round(a,9),round(b,9)])
    examples=[]
    for n,k in [(16,4),(64,8),(256,16),(256,64),(512,256)]:
        vals=[]
        for M in [1,2,4,8,16,32,k+1]:
            if M>k and M!=k+1:continue
            a=support(n,k,M,True);b=support(n,k,M,False)
            assert abs(a-b)<1e-9 and a>=-1e-10
            if M==k+1: assert a==0
            if M==1:
                p=k/n
                assert abs(a+n*(term(p,1)+term(1-p,1))+log2(comb(n,k)))<1e-8
            if vals:assert a<=vals[-1][1]+1e-8
            vals.append([M,round(a,9)])
        examples.append([n,k,vals])
    return dict(two_states=exact,residue=examples)

def advance(v,r,y):
    l=1+v*min(r,511-r)//512
    mps=r>>8
    u,start,shift=(v-l,0,int(v-l<256)) if y==mps else (l,v-l,RENORM[l//8])
    return u<<shift,start,shift

def close(v,w):
    return next(i for i in range(4) if v*(1<<i)>=w)

def rounding(k):return ((k+9)//8)*8
def test_action(ys,rows,candidate,end,use):
    # Action is marked by an EP flag. The baseline-width branch is recomputed
    # from recovered symbols, including at the inverse.
    low=use*510; k=1; w=v=510
    for j,y in enumerate(ys):
        r=candidate[j] if use and j<end else rows[j]
        v,offset,s=advance(v,r,y)
        w=advance(w,rows[j],y)[0]
        low=(low+offset)<<s
        k+=s
        if use and j==end-1:
            z=close(v,w)
            low<<=z;k+=z;v=w
        if j>=end:assert v==w
    low=(low+v-2)<<7
    k+=7
    padded=rounding(k)
    code=((((low>>8)<<1)|1)<<(padded-k-2)).to_bytes(padded//8,"big")
    # Independent inverse maintaining a 9-bit prefix, and refilling from bits.
    bits=iter((b>>i)&1 for b in code for i in range(7,-1,-1))
    def expand(x,s):
        for _ in range(s): x=2*x+next(bits)
        return x
    value=expand(0,9)
    value=expand(value,1)
    chosen=int(value>=510)
    value-=510*chosen
    assert chosen==use
    v=w=510
    for j,y in enumerate(ys):
        r=candidate[j] if chosen and j<end else rows[j]
        l=1+v*min(r,511-r)//512
        less=int(value>=v-l)
        x=(r>>8)^less
        if less:
            value-=v-l
            v=l
            z=min(6,9-l.bit_length())
        else:
            v-=l
            z=int(v<256)
        value=expand(value,z)
        v<<=z
        assert x==y and 0<=value<v
        w=advance(w,rows[j],x)[0]
        if chosen and j==end-1:
            value=expand(value,close(v,w));v=w
            assert value<w
    assert v-2<=value<v
    return k

def action_checks():
    # 2 fixed menus, 2^9 strings, action on/off; one type tests
    # deliberately extreme probabilities. Decoder does not see the truth.
    rows=(50,425,252,0,451,260,14,248,504)
    tested=0
    hist=[0]*4
    for alt in [(480,32,255,436,67,192),(0,510,182,64,312,0)]:
        for ys in product((0,1),repeat=9):
            va=vb=510;ka=kb=0
            for x,r,u in zip(ys,rows,alt):
                va,_,a=advance(va,r,x);ka+=a
                vb,_,b=advance(vb,u,x);kb+=b
            z=close(vb,va)
            hist[z]+=1
            b0=test_action(ys,rows,alt,6,0)
            b1=test_action(ys,rows,alt,6,1)
            assert b0-b1==ka-kb-z
            assert min(rounding(b0),rounding(b1))<=rounding(b0-1)+8
            tested+=2
    return dict(decodes=tested,histogram=hist)

if __name__=="__main__":
    if not __debug__:raise RuntimeError("Assertions must be enabled.")
    ans=json.dumps(dict(support=count_checks(),closed=action_checks()),indent=2)+"\n"
    Path(sys.argv[1]).write_text(ans,encoding='utf8')
    print(json.loads(ans))

