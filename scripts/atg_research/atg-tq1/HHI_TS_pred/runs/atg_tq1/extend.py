import numpy as np
from functools import lru_cache
import cell,probe
from collections import Counter
from itertools import product
widths,marks,costs=probe.test()
widthmap={(r['S'],r['K'],r['even']):r['width'] for r in widths}
@lru_cache(maxsize=None)
def classify(st,x):
    k=cell.key(x);z=cell.FULL[k]
    a,b=probe.signature(x)
    m,m4=costs.get((st,x),(0,0))
    q,end=cell.idx(st,x);moved=0;best=0;equal=False
    for w in z:
        if x==w:continue
        wv,ws=cell.idx(st,w)
        d=sum((v-u)**2 for v,u in zip(q,wv))
        assert ws==end
        if d<=9:
            l,n=probe.signature(w)
            if (l,n)!=(a,b):moved=1
            # separate genuine price decrease from price variation
            if 0.276164003*(l-a)+0.320243403*(n-b)>1e-6:best=1
            if (l,n)==(a,b):equal=True
    return np.array([widthmap[k],int(m>0),int(0<m<=9),int(0<m<=16),int(0<m<=25),moved,best,int(equal),int(0<m4<=9)])
