from data import *
import numpy as np
from itertools import product
cases=np.array(list(product(range(4),repeat=4)))
def make(scopes):
    t=R/'mat';t.mkdir(exist_ok=True);a=[]
    for key in selected(scopes):
        path=t/(key+'.csv')
        if not path.exists():subprocess.run([R/'matrix',get(key),path],check=True)
        a.append(np.loadtxt(path,delimiter=',',skiprows=1))
    return np.vstack(a)
def best(a):
    z=a[:,12:].reshape(-1,4,4)
    rate=lambda v:z[:,range(4),v].min(axis=1)
    base=rate([0]*4)
    allprice=np.hstack([rate(f)[:,None] for f in cases[:]])  # repeated common choice, no signalling
    return base,allprice,z
def describe(a):
    base,allprice,z=best(a);total=base.sum();v=100*(1-allprice.sum(0)/total)
    k=v.argmax()
    return ('G='+''.join(map(str,cases[k])),np.round(v[k],4),'free',round(float(100*(1-z.min(axis=(1,2)).sum()/total)),4),'uniform',np.round(v[::85],4),'invertible',round(float(max(v[j] for j,b in enumerate(cases)if len(set(b))==4)),4))
if __name__=='__main__':
    a=make(['main'])
    for fee in (0,1,2,4,8):
        x=a[a[:,9]==fee]
        print(fee,describe(x))
        for sub,pick in [('small',x[:,7]<=32),('large',x[:,7]>=128)]:
            print(sub,describe(x[pick])[:2])
