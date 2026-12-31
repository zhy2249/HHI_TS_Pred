"""Measure out-of-training logloss on event addresses, not on the values of unknown bits."""
import numpy as np,sys,collections,math
from pathlib import Path
root=Path(sys.argv[1])
def data(f):
    x=[]
    for line in (root/(f+'.txt')).read_text().splitlines():
        _,name,n=line.split()
        for i in range(int(n)):
            p=root/'data'/name
            a=np.fromfile(p/(str(i)+'.ep'),'<u2').reshape(-1,8)
            z=np.fromfile(p/(str(i)+'.ev'),'<u2').reshape(-1,4)
            assert np.array_equal(z[z[:,0]==65534,3]>>8,a[:,-1])
            x.append(a)
    return np.vstack(x).astype('i8')
tr=data('fit')
te=data('dev')
src=(Path(__file__).parent.parent/'atg_e81/observer/CABACReader.cpp').read_text().splitlines()
def rate(a,b,feature):
    def key(y):return np.ravel_multi_index(tuple(np.minimum(y[:,j],n-1) for j,n in feature),tuple(n for j,n in feature))
    bins=key(a);idx=key(b);n=max(bins.max(),idx.max())+1
    q=(np.bincount(bins,weights=a[:,-1],minlength=n)+6)/(np.bincount(bins,minlength=n)+12)
    return float((1+np.log2(np.where(b[:,-1],q[idx],1-q[idx]))).sum())
rows=[]
for i in set(te[:,0]):
    a,b=tr[tr[:,0]==i],te[te[:,0]==i]
    if len(a)==0:continue
    fits=[[(1,16)],[(1,16),(2,8),(4,16)],[(1,16),(2,8),(3,64),(5,12)]]
    rows.append((int(i),len(a),len(b),b[:,-1].mean(),*[rate(a,b,v) for v in fits],src[i-1].strip()[:71]))
for row in sorted(rows,key=lambda x:-max(x[4:-1])):
    print(*[round(float(v),2) if isinstance(v,float) else v for v in row])
print('total',len(te),[sum(z[k] for z in rows) for k in (4,5,6)])
