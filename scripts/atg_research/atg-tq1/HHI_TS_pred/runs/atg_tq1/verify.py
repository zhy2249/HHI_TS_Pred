from itertools import product
from math import isclose
from collections import Counter
from fractions import Fraction
import numpy as np
import cell, probe, connected
import csv
def verify():
    # test truth tables against the four-state transition constant and the exact
    # rank of linear constraints for all additive price rules on 0,...,7
    n,detail=connected.calc()
    assert n==Counter({(1,1,1):178,(2,2,1):8})
    assert len(cell.FULL)==186 and sum(map(len,cell.FULL.values()))==32768
    assert max(map(len,cell.FULL.values()))==735
    widths,_,_=probe.test()
    assert max(q['width'] for q in widths)==20
    # Rank >= 33 by modular elimination, <=33 via the distinct S and K vectors.
    mod=1009
    basis={}
    def vec(w):
        z=np.zeros(35,dtype='i8')
        for i,x in enumerate(w):
            if x:z[7*i+x-1]=1
        return z
    for words in cell.FULL.values():
        a=vec(words[0])
        for w in words[1:]:
            v=(vec(w)-a)%mod
            while np.any(v):
                p=int(np.flatnonzero(v)[0])
                if p not in basis:
                    basis[p]=v*pow(int(v[p]),-1,mod)%mod;break
                v=(v-v[p]*basis[p])%mod
    assert len(basis)==33
    # Every switch threshold of the remaining group is attainable in the model.
    for h in range(1,17):
        b={0};threshold=set()
        for i in range(h):
            threshold|={8+t for t in b}
            b={t+1+v for t in b for v in range(8)}
        assert threshold==set(range(8,8*h+1))
    # Compare exact response rows and proposed quotient for all possible subgraphs of
    # length 2, with both clipped and unclipped fixed stencil contributions, arbitrary loads.
    nrows=0
    for edge in (0,1):
        byclass={};byrow={}
        for b in range(19):
            for M in range(13):
                for E in range(10):
                    # First site has the same fixed stencil, second varies.
                    k=(min(max(b-7,0),9),)
                    if b>=9:k+=(min(E,6),min(M,9) if edge and b>=10 else min(5,(M+1)//2))
                    def out(x):
                        a=min(x,8+x%2)
                        return (-1,-1) if b-1-min(7,x)<8 else (min(5,(M+edge*a+1)//2),min(6,E+edge*(a-int(a>0))))
                    row=(b>=8,tuple(out(x) for x in range(11)))
                    assert byclass.setdefault(k,row)==row and byrow.setdefault(row,k)==k
                    nrows+=1
    # Conditional class model and comparison in the text.
    def step(s,x):return (587280912>>((s<<3)+((x&1)<<2)))&15
    def t8(s,x):return (6274468666787591456>>((s<<3)+((x&1)<<2)))&15
    for s in range(4):
        for x in range(8):assert step(s,x)==((s&1)<<1)^((s>>1)^(x&1))
    for st in range(4):
        for a,b,c in product(range(8),repeat=3):
            if abs(c-a)!=1:continue
            x,y=cell.idx(st,[a,b,c]);p,q=cell.idx(st,[c,b,a])
            assert y==q
            if min(c,a)<=1:
                v=2 if min(a,c)>0 else 2-(st&1)
                w=2 if min(a,c)>0 else 2-(step(step(st,a),b)&1)
                assert sum((i-j)**2 for i,j in zip(x,p))==v*v+w*w+int(bool(b))
    assert t8(t8(t8(0,1),0),0)!=t8(t8(t8(0,0),0),1)
    print('5 levels: 32768 words x 4 initial states. #classes 186. maximum 735. max profiles 20.')
    print('connected by 2, 3, 4 edits:',n)
    print('additive rank (mod 1009) =',len(basis))
    print('two-site response signatures:',nrows, 'rows. h=1..16 all thresholds.')
    print('all four-state entries, one-step exchanges, and eight-state counterexample passed')
if __name__=='__main__':verify()
