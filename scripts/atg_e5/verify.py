#!/usr/bin/env python3
"""Independent finite checks for the ATG5 paper. Python 3.10+, no video or packages."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import log2, sqrt, pi, fsum
from pathlib import Path
import json, sys

def circular_checks():
    # Ordered leaves. The depth of each break uniquely encodes a hierarchy.
    trees = windows = groups = 0
    for n in range(1, 9):
        for cuts in product((1, 2, 3), repeat=n-1):
            trees += 1
            levels = [[0]*n]
            for i in (1, 2, 3):
                ids = [0]
                for depth in cuts:
                    ids.append(ids[-1]+(depth <= i))
                levels.append(ids)
            parts = [([*range(n)], [])]
            for depth in (3, 2, 1):
                new = []
                for rows, signature in parts:
                    child = defaultdict(set)
                    sub = defaultdict(list)
                    for j in rows:
                        child[levels[depth-1][j]].add(levels[depth][j])
                    for j in rows:
                        d = len(child[levels[depth-1][j]]).bit_length() - 1
                        sub[d].append(j)
                    for d, subrows in sub.items():
                        new.append((subrows, [1 << d]+signature))
                parts = new
            assert sorted(x for S, _ in parts for x in S) == list(range(n))
            assert len(parts) <= n.bit_length()**3
            for rows, sig in parts:
                groups += 1
                widths = [1]
                for i, d in enumerate(sig, 1):
                    counts = defaultdict(set)
                    for j in rows:
                        counts[levels[i-1][j]].add(levels[i][j])
                    assert all(d <= len(v) < 2*d for v in counts.values())
                    widths.append(widths[-1]*d)
                p = len(rows)
                for l in range(1, p+1):
                    hits = Counter()
                    for s in range(p):
                        selected = (rows+rows)[s:s+l]
                        hits.update(selected)
                        windows += 1
                        for i in (1, 2, 3):
                            m = len({levels[i][j] for j in selected})
                            assert (m-2)*(widths[-1]//widths[i]) <= l-2 or l == 1
                    assert set(hits.values()) == {l} and len(hits) == p
    return dict(trees=trees, classes=groups, windows=windows)

def moment_checks():
    # Contract the first output leg of all signed 2x2 rows. Units are 1/4.
    rows = 0
    signs = list(product((-1,1),repeat=4))
    for v in product(range(-3,8),repeat=4):
        e = sum((a-4*(j==0))**2 for j,a in enumerate(v))
        if e >= 16:
            continue
        rows += 1
        a = v[0]
        assert a > 0 and (16-e)*sum(t*t for t in v) <= 16*a*a
        assert sum(t*t for t in v) <= 8*a*a
        out = []
        for u,w,y,z in signs:
            out.append((u*y*(u*y*v[0]+w*y*v[2]), u*y*(u*z*v[1]+w*z*v[3])))
        assert [sum(t) for t in zip(*out)] == [len(signs)*a,0]
        assert sum(x*x+y*y for x,y in out)==len(signs)*sum(t*t for t in v)
        # Explicit 2-copy variance after averaging, with the factor 1/4 cleared.
        assert sum((x+p-2*a)**2+(y+q)**2 for x,y in out for p,q in out) == \
            2*len(signs)**2*sum(t*t for t in v[1:])
    return dict(rows=rows, sign_pairs=rows*len(signs)**2)

def paths(r):
    # Enumerate every partition into contiguous stages. No analytical envelope.
    k = len(r)
    for switches in product((0,1),repeat=k-1):
        v, amount = [], 0
        for i, bit in enumerate(switches+(1,)):
            if bit:
                amount += r[i]
                v.extend([amount]*(i+1-len(v)))
        yield tuple(v)

def helper_checks():
    cases = true_count = witnesses = 0
    for k in range(1,6):
        for r in combinations_with_replacement(range(4),k):
            P = list(paths(r))
            m = next((i for i,a in enumerate(r) if a), None)
            # Positive theorem prediction: a single path per j suffices.
            # Negative prediction: explicitly find a separating dual weight.
            weights = [tuple(1*(i==l) + (r[-1]+1)*(i==j) for i in range(k))
                       for j,l in [(k-1,m if m is not None else 0)] +
                       [(i,i+1) for i in range(k-1)]]
            def dot(a,b):
                return sum(x*y for x,y in zip(a,b))
            probes = [(w,min(dot(w,v) for v in P)) for w in weights]
            for s in combinations_with_replacement(range(8),k):
                cases += 1
                pred = (m is None or s[m] >= r[-1]-r[m]) and all(
                    r[i]==r[i+1] or s[i+1]-s[i]>=r[i] for i in range(k-1))
                if pred:
                    true_count += 1
                    for j in range(k):
                        cap = [a+b-s[j]*(i>=j) for i,(a,b) in enumerate(zip(r,s))]
                        assert any(all(x<=y for x,y in zip(v,cap)) for v in P), (r,s,j)
                else:
                    joint = tuple(x+y for x,y in zip(r,s))
                    assert any(upper + max(s[j]*sum(w[j:]) for j in range(k))
                               > dot(w,joint) for w,upper in probes), (r,s)
                    witnesses += 1
    return dict(instances=cases, feasible=true_count, separated=witnesses)

def pareto_one():
    # Exact block n=1. Maximal coarse cells are (row or column,early value).
    # Under a coarse cell a fine cell additionally fixes row and late value.
    a,b,q = 4,2,2
    cache = {}
    def row_cost(R,C):
        # Which late values are assigned to each eligible row parent?
        key = R,C
        if key in cache:
            return cache[key]
        best = 10**4
        for masks in product(*(range(1 << a) if i in R else (0,) for i in range(q))):
            early = {i for i,x in enumerate(masks) if x}
            missing_late = a-(masks[0] | masks[1]).bit_count()
            score = sum(x.bit_count() for x in masks)
            # Each column parent can supply one early label and one late label
            # per child. A missing early value needs its corresponding parent.
            for col in C:
                missing = set(range(q))-early
                if not missing.issubset(col) or (missing_late and not col):
                    score = 10**4
                    break
                score += max(len(missing),missing_late)
            best = min(best,score)
        cache[key] = best
        return best
    vals = {}
    for m in range(1<<((a+b)*q)):
        def eligible(t):
            return tuple(i for i in range(q) if m & (1 << (q*t+i)))
        C = tuple(eligible(a+j) for j in range(b))
        cost = sum(row_cost(eligible(i),C) for i in range(a))
        if cost<10**4:
            k = m.bit_count()
            vals[k] = min(vals.get(k,10**4),cost)
    front = [(k,vals[k]) for k in sorted(vals)
             if all(vals[h]>vals[k] for h in vals if h<k)]
    assert front[0][0]==a and front[-1][1]==a*a and front[0][1]>a*a
    return dict(subsets=1<<((a+b)*q), pareto=front)

def binary(w):
    return sum(-v*log2(v) for v in (w,1-w) if v>0)
def H3(w):
    return binary(w)+1-w
def root_cost(n,keep):
    # Integer allocation, only the final log-sum is floating point.
    # With fine lossless, the concave cost is minimized by filling large bins first.
    terms, count = [], 1
    for j in range(n,-1,-1):
        full, rest = divmod(keep,1<<j)
        used = min(full,count)
        if used:
            terms.append(log2(used)+j/2)
        keep -= used << j
        if used < count:
            assert keep==rest
            if rest:
                terms.append(0.5*log2(rest))
            keep=0
        if not keep:
            break
        count = count*j//(n-j+1)
    assert keep==0 and terms
    m = max(terms)
    return (m + log2(fsum(2.0**(x-m) for x in terms)))/n

def limits():
    h = log2(3)
    def root(a,l,r,less):
        for _ in range(65):
            mid = (l+r)/2
            if (h-H3(mid)>a)==less:
                l = mid
            else:
                r = mid
        return (l+r)/2
    x = root(1/4,0,1/3,True)
    y = root(1/128,1/3,1/(1+sqrt(2)),False)
    target = [h-1/4-(1-x)/2, (h+binary(1/3))/2, binary(y)+(1-y)/2,
              log2(1+sqrt(2))]
    data = []
    for n in (128,256,512,1024,2048,4096):
        N=3**n
        vals = [root_cost(n,K) for K in
                ((N+(1<<(n//4))-1)>>(n//4), (N+1)//2, N-(N>>(n//128)),N)]
        assert vals == sorted(vals) and abs(vals[-1]-target[-1]) < 1e-12
        data.append([n]+[round(x,9) for x in vals])
    assert max(abs(a-b) for a,b in zip(data[-1][1:],target)) < 0.004
    return dict(analytical=[round(x,9) for x in target], finite=data)

def denominator():
    instances = 0
    for n in range(2,10):
        for q in (1,2,3,4):
            t=2**q
            Z=[[F(t)**(i-j) for j in range(n)] for i in range(n)]
            assert all(Z[i][j] == Z[i][0]*Z[0][j] for i in range(n) for j in range(n))
            assert all(Z[i][j]%t==0 for i in range(n) for j in range(i))
            assert sum(Z[i][j]**2 for j in range(n) for i in range(j))/n < F(1,t*t-1)
            instances += 1
    return instances

def third_order():
    # Log-sum with a stable common scale. Brute force for small n separately.
    def logsum(terms):
        u = max(terms)
        return u+log2(fsum(2**(v-u) for v in terms))
    def half(n,alpha):
        m = n//2
        terms, count = [], 1
        for j in range(m+1):
            terms.append(log2(count)+alpha*j-(j==m))
            count = count*(n-j)//(j+1)
        return logsum(terms)
    def constant(alpha):
        return log2(sqrt(2/pi)*(.5+1/(2**alpha-1)))
    C = constant(1)/2-constant(.5)
    values = []
    for n in (2,4,16,64,256,1024,4096,16384,32768,65536):
        A = half(n,.5)
        B = (n+half(n,1))/2
        m=n//2
        assert log2(m+1)-10 <= 4*(B-A) <= 8+log2(4*m+1)
        values.append([n]+[round(x,9) for x in (A,B,B-A,B-A-log2(n)/4)])
        if n==2:
            # Each of 4 coarse words carries 1/4 of the mass.
            z = [1,2,2,4]
            best = min(sum(sqrt(t) for t in sel)
                for sel in product(*(range(d+1) for d in z))
                if sum(F(t,d) for t,d in zip(sel,z))>=2)
            assert abs(log2(best)-A)<1e-12
            probs = sorted([F(1,4)]*2+[F(1,8)]*4)
            rows = sorted((x*y for x in probs for y in probs),reverse=True)
            needed = next(i for i in range(1,len(rows)+1) if sum(rows[:i])>=F(1,2))
            assert abs(log2(needed)*.5-B)<1e-12
    assert abs(values[-1][-1]-C)<.002
    return dict(offset=round(C,9), finite=values)

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    report = dict(circular=circular_checks(), signs=moment_checks(),
                  helper=helper_checks(), grid=pareto_one(),
                  denominator_examples=denominator(), spectrum=limits(), third=third_order())
    data = json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if len(sys.argv)==2:
        out = Path(sys.argv[1])
        out.write_text(data,encoding="utf-8")
    print(data,end="")
