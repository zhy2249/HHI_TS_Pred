"""Independent small finite relations, support grammar and gain checks."""
from itertools import product
from collections import defaultdict
from math import log2


def check(ok):
    if not ok:
        raise AssertionError


def interface_test():
    families=active=passed=0
    # Prefix 0,10,11. Each alphabet below holds contiguous slices of 3,4,5 bits.
    # A returned word consumes a common active prefix followed by the
    # initial g bits of the yet untouched tail. No division-based lift.
    supports=[range(4),range(8,12),range(24,32)]
    options=[[list(r)[i:j] for i in range(len(r)) for j in range(i+1,len(r)+1)] for r in supports]
    for fam in product(*options):
        histogram=[]
        for tail in range(4):
            branches=[[(h,z) for z in v if z%(2**h)==tail>>(2-h)]
                      for h,v in enumerate(fam)]
            ranks=sum(branches,[])
            histogram.append(len(ranks))
            for i,(h,z) in enumerate(ranks):
                alt=[(p,q) for p in range(h+1) for q in fam[p]
                     if q%(2**p)==(z%(2**h))>>(h-p)]
                check(alt.index((h,z))==i)
                active+=1
        floor=sum(len(v)//(1<<h) for h,v in enumerate(fam))
        check(floor<=min(histogram)<=sum(histogram)//4)
        passed+=min(histogram)>floor
        families+=1
    return families,active,passed


def bo_test():
    groups=defaultdict(list)
    for start,values in product(range(32),product(range(-2,3),repeat=4)):
        a=[0]*32
        for j,x in enumerate(values):a[(start+j)%32]=x
        groups[tuple(a)].append((start,values))
    for table,options in groups.items():
        lengths=set()
        for start,v in options:
            nz=[j for j,x in enumerate(v) if x]
            k=32 if not nz else 4-(nz[-1]-nz[0])
            check(len(options)==k)
            lengths.add(5+sum(1+abs(c)+(c!=0) for c in v))
        check(len(lengths)==1)
    return len(groups),sum(map(len,groups.values()))


def binary_test():
    n=0
    for m,l,g,d in product(range(1,17), range(1,17),range(6),range(1,6)):
        e=2**g
        capacity=(m+l//e)*d
        for r in range(e):
            for word in range(capacity):
                ordinal,label=divmod(word,d)
                if ordinal<m:
                    t=ordinal
                else:
                    z=(ordinal-m)*e+r
                    check(z<l and z%e==r)
                    t=m+z//e
                check(t*d+label==word)
                n+=1
        check((m+min(len(range(t,l,e)) for t in range(e)))*d==capacity)
    return n


def minimax_test():
    count=tight=0
    for e,price,d in product(range(1,65),[8,18,50,162],range(-15,16)):
        p0=price*log2(1+2**(-d))
        p1=price*log2(1+2**d)
        t=max(0,min(1,(e-price*d)/(2*e)))
        risk=lambda x:max(x*x*e-p0,(1-x)**2*e-p1)
        check(risk(t)<=min(risk(j/128) for j in range(129))+1e-10)
        check((risk(t)<=1e-10)==(e**.5<=p0**.5+p1**.5+1e-10))
        count+=1
        tight+=risk(t)<=1e-10
    return count,tight


if __name__=='__main__':
    print('two path checks',binary_test())
    print('three path families / inverses / strict refinements',interface_test())
    print('BO distinct tables / descriptions',bo_test())
    print('price-bound tests / feasible',minimax_test())
