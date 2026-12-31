#!/usr/bin/env python3
"""Finite mathematical checks only.  No video input or external packages."""
import sys, json
from math import log2,ceil
from itertools import product
from fractions import Fraction as F
from collections import Counter, defaultdict
from pathlib import Path

def spaces(n):
    # Each binary subspace is produced by adjoining single vectors.
    ans = {frozenset((0,))}
    for i in range(1,1<<n):
        new={S.union(x^i for x in S) for S in ans}
        ans.update(new)
    return sorted(ans,key=lambda s:(len(s),sorted(s)))

def binary(x,n):return tuple(x>>i&1 for i in range(n))

def best_state(rows, capacities):
    # Exact DP over nonlinear predictors. A state is a binary partition
    # of the row indices. Values exponentiate the TOTAL loss over all rows.
    paths={(0,)*len(rows):F(1)}
    n=len(rows[0])
    for i in range(n):
        nexts={}
        for s,v in paths.items():
            events=[(u,y[i]) for u,y in zip(s,rows)]
            count=Counter(events)
            step=v
            for c in Counter(s).values():step*=c**c
            for c in count.values():step/=c**c
            cells={a:j for j,a in enumerate(sorted(count))}
            # Quotient state names by exchange of the two labels.
            for subset in range(1 if i==n-1 or not capacities[i] else 1<<(len(cells)-1)):
                t=tuple(subset>>cells[a]&1 for a in events)
                if t not in nexts or step<nexts[t]:nexts[t]=step
        paths=nexts
    return min(paths.values())

def dim(C):
    assert len(C) and not len(C)&(len(C)-1)
    return len(C).bit_length()-1

def minspan(C,n):
    # Greedy shortest vectors from the dual. Check both endpoint sets.
    dual=sorted([h for h in range(1,1<<n)
            if all((y&h).bit_count()%2==0 for y in C)],
            key=lambda h:(h.bit_length()-(h&-h).bit_length(),h))
    span={0};basis=[]
    for h in dual:
        if h not in span:
            basis.append(h)
            span=span|{v^h for v in span}
    edges=[((h&-h).bit_length()-1,h.bit_length()-1) for h in basis]
    assert len(set(a for a,_ in edges))==len(set(j for _,j in edges))==len(edges)==n-dim(C)
    return edges

def exact_small():
    n=4
    cases=0;strict=0
    hist=Counter()
    for C in spaces(n):
        words=sorted(C)
        rows=[binary(x,n) for x in words]
        def project(l,r):return dim({x[l:r] for x in rows})
        edges=minspan(C,n)
        for i in range(n):
            for j in range(i+1,n):
                w=project(i,j)+project(i+1,j+1)-project(i+1,j)-project(i,j+1)
                assert w==edges.count((i,j))
        for m in product((0,1),repeat=n-1):
            dual=[]
            for cuts in product((0,1),repeat=n-1):
                c=[t+1 for t,x in enumerate(cuts) if x]
                seg=[0]+c+[n]
                dual.append(sum(project(a,b) for a,b in zip(seg,seg[1:]))-sum(m[t-1] for t in c))
            lower=max(dual)
            feasible=[]
            for sel in product((0,1),repeat=len(edges)):
                if all(sum(x for x,(i,j) in zip(sel,edges) if i<=t<j)<=m[t] for t in range(n-1)):
                    feasible.append(n-sum(sel))
            assert min(feasible)==lower
            # Rank bounded and state models are squeezed by the same numbers.
            opt=best_state(rows,m)
            assert opt==2**(len(C)*lower),(rows,m,opt,lower)
            delta=lower-dim(C)
            strict+=delta>max(0,max(project(0,t)+project(t,n)-dim(C)-m[t-1] for t in range(1,n)))
            hist[str(delta)]+=1
            cases+=1
    return dict(spaces=len(spaces(n)),profiles=cases,more_than_single_cut=strict,
                overhead=dict(sorted(hist.items())))

def address():
    cost=[]
    for hard in (False,True):
        rows=[(a,b,c,j,a^((b,c)[j] if hard else 0)) for a,b,c,j in product((0,1),repeat=4)]
        opt=best_state(rows,(1,1,1,1))
        if hard: assert opt==2**64*F(12**12,4**4*8**8)
        else:assert opt==2**64
        cost.append(round(log2(opt)/16,10))
    checks=0
    for k in range(1,6):
        d=1<<k
        for m in range(2,d+1):
            choice=sorted(range(d),key=lambda x:f"{x:0{k}b}"[::-1])[-m:]
            assert d-1 in choice
            for t in range(1,k+1):
                suffixes={tuple(sorted(j%(1<<(k-t)) for j in choice if j>>(k-t)==a)) for a in range(1<<t)}
                assert len(suffixes)<=2
                assert sum(2**len(s) for s in suffixes)<=2**m
                checks+=1
    return dict(one_bit_costs=cost,layer_checks=checks)

def rank(labels):
    span={0}
    for h in labels:
        if h not in span:span=span|{v^h for v in span}
    return span

def defect_chain():
    # Integer distributions on a 3-bit space. Entropy evaluated in product form.
    all_spaces=spaces(3)
    pop=[]
    for mask in range(1,256):pop.append([1 if mask>>x&1 else 0 for x in range(8)])
    pop += [[1,2,1,4,3,0,2,5],[0,0,3,1,1,1,1,9],[4,2,3,1,2,1,4,1]]
    tested=0
    for dist in pop:
        n=sum(dist)
        # values[E]=2^(n*d(E)), giving exact comparisons of slopes and sums.
        values={}
        for E in all_spaces:
            groups=Counter()
            for x,c in enumerate(dist):
                if c:groups[tuple((x&b).bit_count()%2 for b in E)]+=c
            v=F(1<<(n*dim(E)),n**n)
            for c in groups.values():v*=c**c
            values[E]=v
        chain=[all_spaces[0]]
        while dim(chain[-1])<3:
            here=chain[-1]
            choices=[E for E in all_spaces if here<E]
            chain.append(max(choices,key=lambda E:(values[E]/values[here])**(6//(dim(E)-dim(here)))))
        slopes=[(values[B]/values[A])**(6//(dim(B)-dim(A))) for A,B in zip(chain,chain[1:])]
        assert slopes==sorted(slopes,reverse=True) and slopes[0]<=2**(6*n) and slopes[-1]>=1
        for W in all_spaces:
            amt=F(1)
            for (A,B),s in zip(zip(chain,chain[1:]),slopes):amt*=s**(dim(W&B)-dim(W&A))
            assert values[W]**6<=amt
            if dim(W)==3:assert values[W]**6==amt
            tested+=1
    return dict(distributions=len(pop),subspaces=len(all_spaces),pairs=tested)

def h(x):
    return -sum(v*log2(v) for v in (x,1-x) if v>0)
def noisy():
    # Perfect [15,11] code. Check all inputs without enumerating long strings.
    buckets=Counter(); errors=Counter()
    def syndrome(y):
        z=0
        for i in range(1,16):
            if y>>(i-1)&1:z^=i
        return z
    for x in range(1<<15):
        e=syndrome(x)
        a=x^(1<<(e-1)) if e else x
        assert not syndrome(a) and (x^a).bit_count()<=1
        buckets[a]+=1
        errors[x^a]+=1
    assert len(buckets)==2048 and set(buckets.values())=={16}
    assert len(errors)==16 and set(errors.values())=={2048}
    assert (3**24)**180 * 2**(128*240)<(9**9*23**23)**240 * 2**(32*180)
    linear=180*(1-h(.25)); nonlinear=240*(1-h(9/32))
    assert nonlinear > linear > 30
    # Exact channel calculation for 3 overlapping noisy parity checks.
    # Check rows A+B+C, B+C+D and C+D+E. Syndrome errors independent.
    weights=defaultdict(F)
    for a,b in product((0,1),repeat=2):
        for e,f,g in product((0,1),repeat=3):
            c=a^b^e;d=b^c^f;z=c^d^g
            weights[a,b,c,d,z]=F(1,4)*F(1 if e else 3,4)*F(1 if f else 7,8)*F(1 if g else 1,2)
    def ent(i,j):
        loc=defaultdict(F)
        for k,w in weights.items():loc[k[i:j]]+=w
        return -sum(float(w)*log2(w) for w in loc.values())
    for i in range(5):
        for j in range(i+1,5):
            weight=ent(i,j)+ent(i+1,j+1)-ent(i+1,j)-ent(i,j+1)
            assert abs(weight-({(0,2):1-h(.25),(1,3):1-h(.125)}.get((i,j),0)))<1e-10
    return dict(groups=len(buckets),affine_gain=round(linear,9),nonlinear_gain=round(nonlinear,9),
             gap=round(nonlinear-linear,9),interleaved_gain=round(240*(1-h(.25)),9),noisy_cells=10)

def range_checks():
    rr=(6,5,4,4,3,3,3,3)+(2,)*8+(1,)*16
    def step(v,f,lps):
        q=v*f//512+1
        t=q if lps else v-q
        k=rr[q//8] if lps else int(t<256)
        return t<<k,k
    for v in range(64,511):
        for f in range(256):
            for x in (0,1):
                w,k=step(v,f,x)
                assert 64<=w<=510
    counts=[0]*4
    for v in range(64,511):
        for w in range(64,511):
            a=min(k for k in range(4) if v<<k>=w)
            counts[a]+=1
            assert (v<<a)>=w and (a==0 or (v<<(a-1))<w)
    for k in range(256):
        bits=lambda t:8*((t+9)//8)
        for other in range(256):
            assert bits(k)-bits(other)==8*((bits(k)-k-2+k-other)//8)
    # Two different histories from width 510; only their suffix is common.
    assert step(510,0,1)[0]==64 and step(510,2,1)[0]==128
    x=64;y=128;extra=0
    for i in range(2048):
        x,l=step(x,248,0);y,k=step(y,248,0)
        extra+=l-k
        assert x==64 and y>64
    assert extra>16
    return dict(states=447,transitions=447*512,closure_counts=counts,
        signed_rounding=256**2,suffix_length=2048,shift_difference=extra)

def main():
    if not __debug__:raise RuntimeError("Assertions must be enabled.")
    results=dict(affine=exact_small(),query=address(),defect=defect_chain(),noisy=noisy(),widths=range_checks())
    body=json.dumps(results,indent=2)+"\n";print(body,end="")
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(body,encoding="utf8")
if __name__=="__main__":main()
