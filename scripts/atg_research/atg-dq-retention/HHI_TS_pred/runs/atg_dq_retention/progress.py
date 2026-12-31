import numpy as np
from ref import *
def preview(k,folder='m1',blocks=90000):
    path=R/folder/k
    visits=(path/'visits.csv').read_bytes().splitlines(keepends=True)
    if len(visits)<=2:return
    visits=np.loadtxt(visits[1:-1],delimiter=',',ndmin=2)[:blocks]
    g=[]
    with (path/'paths.csv').open()as f:
        next(f)
        for row in f:
           if not row.endswith('\n'):break
           if int(row.split(',')[0])>len(visits):break
           g.append(row)
    p=np.loadtxt(g,delimiter=',',usecols=(0,1,2,4,11,12,22,23,24),ndmin=2)
    j=p[:,0].astype(int)-1
    rates=p[:,-1]/32768+p[:,-2]/visits[j,12]
    m=p[:,2].astype(int)
    price=np.full((len(visits),6),np.inf)
    np.minimum.at(price,(j,m),rates)
    one=price[:,0,None]-np.minimum.accumulate(price,axis=1)
    _,sel=np.unique(visits[:,1],return_index=True)
    print(k,len(visits),len(sel),np.round(one[sel].sum(0),2),'counts',(one[sel,1:]-one[sel,:-1]>1.e-8).sum(0),flush=True)
if __name__=='__main__':
 for k in keys:preview(k)
