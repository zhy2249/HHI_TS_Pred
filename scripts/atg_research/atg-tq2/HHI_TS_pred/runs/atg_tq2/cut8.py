from common import *
from itertools import product
import numpy as np
def parse(p):
    a=p.read_text().splitlines()
    d,f,k=map(int,a[0].split())
    fields=[list(map(int,x.split())) for x in a[1:1+f]]
    w=np.array([list(map(int,x.split())) for x in a[f+1:]],dtype='i4')
    assert w.shape==(k,d)
    return d,f,k,fields,w
def arc(v,d):
    # Cut directly after a longest empty gap. When tied, use the smallest absolute midpoint.
    a=np.unique(v%d); gaps=np.diff(np.r_[a,a[0]+d])
    width=d-int(gaps.max())
    c=min([int(a[(i+1)%len(a)])for i in np.where(gaps==gaps.max())[0]],key=lambda b:(min((2*b+width)%(2*d),(-2*b-width)%(2*d)),b))
    r=c+(v-c)%d
    assert int(r.max()-r.min())==width and np.all((v-r)%d==0)
    return r
def verify_arc():
    for d in range(2,8):
        for v in product(range(d),repeat=3):
            a=np.array(v)
            assert np.ptp(arc(a,d))==min(np.ptp((a-b)%d)for b in range(d))
def convert(step=4,naive=False):
    name=('headplain'if naive else 'headgrid')+str(step)
    d,f,k,fields,w=parse(R/'head/0_12.tq')
    q=np.zeros_like(w);low=np.zeros(d,int);high=low.copy()
    for _,i,n,*_ in fields:
        sl=slice(i,i+n+1)
        for j in range(d):
            a=w[sl,j]
            r=(a+step//2)%step-step//2 if naive else arc(a,step)
            u=(a-r)//step
            q[sl,j]=u-(u.min()+u.max()+1)//2
        e=w[sl]-step*q[sl]
        low+=e.min(axis=0);high+=e.max(axis=0)
    bias=(low+high)//2
    budget=np.maximum(bias-low,high-bias)
    assert q.min()>=-128 and q.max()<=127 and np.abs(bias).max()<32768
    bits=int(np.ceil(np.log2(2*max(q.max()+1,-q.min()))))
    print(name,q.min(),q.max(),bits, 'bounds',budget.min(),budget.mean(),budget.max(), 'bias',abs(bias).max())
    # Native 8-bit packed model, one byte per signed entry and no implicit trainable weights.
    h=bytes([ord('T'),ord('Q'),2,step])+np.array([k,f],dtype='<u2').tobytes()
    for field,first,m,*cuts in fields:
        assert m<256 and 0<=field<128
        h+=bytes([field,m])+np.array(cuts,dtype='<i2').tobytes()
    h+=bias.astype('<i2').tobytes()+q.astype('i1').tobytes()
    (R/(name+'.bin')).write_bytes(h)
    save(R/(name+'.csv'),[dict(j=j,low=low[j],high=high[j],bias=bias[j],worst=budget[j])for j in range(d)])
    print('bytes',len(h),'digest',sha(R/(name+'.bin')))
if __name__=='__main__':
    verify_arc()
    for st in (4,):
        for naive in [False,True]:convert(st,naive)
