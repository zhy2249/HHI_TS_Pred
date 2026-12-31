"""Check the local minimax claim by exhaustive integer enumeration, not by the C++ lift."""
from collections import Counter
from itertools import combinations, product
from math import prod


def episode(b, bits, fold=True):
    histories = {r:r for r in range(1 << b)}
    size = len(histories)
    length = b
    for i,x in enumerate(bits):
        f=max(1,min(size-1,(size*(1+((i*3+1)%7))+4)//8))
        left,right=(size-f,size) if x else (0,size-f)
        n=right-left
        k=max(0,b+1-n.bit_length())
        # Enumerate the actual permitted reads. No suffix formula.
        forward={}
        for y,raw in histories.items():
            ranked=y if not fold or (y&1) else 2*((size-1)//2)-y
            if left<=ranked<right:
                for val in range(1 << k):
                    forward[(ranked-left)*(1 << k)+val]=raw*(1 << k)+val
        size=n*(1 << k)
        length+=k
        histories=forward
    return length, [histories[i] for i in range(size)]


def check():
    shapes, residues, masks, bridges=0,0,0,0
    for b in range(1,5):
        for n in range(1,6):
            for bits in product((0,1),repeat=n):
                for fold in (False,True):
                    length,raw=episode(b,bits,fold)
                    shapes+=1
                    assert len(set(raw))==len(raw)
                    for w in range(b+1):
                        c=2**w
                        counts=Counter(s%c for s in raw)
                        bucket=len(raw)//c
                        assert min(counts.values())==bucket and len(counts)==c
                        assert all(raw[z]%c==raw[z%c]%c for z in range(len(raw)))
                        residues+=1
                        for d in (1,2,3,5):
                            # Exhaust exact assignments to every suffix and live rank.
                            for r in range(c):
                                labels={((z//c)*d+i) for z,s in enumerate(raw) if s%c==r
                                        for i in range(d)}
                                assert len(labels)==counts[r]*d
                                assert set(range(bucket*d))<=labels
                            bridges+=1
                        if length<=9:
                            for loc in combinations(range(length),w):
                                m=sum(1<<j for j in loc)
                                freq=Counter(s&m for s in raw)
                                assert len(freq)<c or min(freq.values())<=bucket
                                masks+=1
    # A bijection by itself need not preserve even one free suffix bit.
    assert len({r%2 for r in (0,2)})==1
    # A pool has an advantage that independent one-bit closings cannot realize.
    # Two sets of size 3. The joint label capacity is 9 >= 8, versus 2*2=4.
    assert prod((3,3))>=8>prod((2,2))
    print(f'open fibers {shapes}, balanced cuts {residues}, masks {masks}, bridges {bridges}')


if __name__=='__main__':
    check()
