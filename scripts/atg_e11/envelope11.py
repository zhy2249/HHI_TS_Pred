from common11 import *
import certificate11
import numpy as np
from math import inf
def run():
    target=R/'diagnosis'
    table=[]
    for v in rows(R/'splice.csv'):
        k=v['case'];f=R/'splice_run'/k/'pricing.bin';assert sha(f)==v['prices']
        t=np.fromfile(f,dtype=[('id','<u8'),('v','<i4',10)])['v']
        idx=np.flatnonzero(t[:,0]==0)
        raw=next(int(t['bits'])for t in rows(R/'cases.csv')if t['case']==k)
        c=t[:,7]
        for name,label in [('end',c&3),('lanes',(c>>2)&3),('mod3',(c>>4)&3),('second',(c>>8)&3)]:
            for d in (1,2):
                active=t[:,5]>=d
                if name=='end':active&=t[:,0]!=2
                err=(t[:,6]^label)&((1<<d)-1)
                h=[]
                for i,j in zip(idx,np.r_[idx[1:],len(t)]):
                    if not active[i]:continue
                    costs={}
                    for r in range(i,j):
                        if active[r]:
                            v0=int(err[r]).bit_count()
                            costs[v0]=min(costs.get(v0,10**9),int(t[r,1]))
                    assert min(costs.values())==0
                    h.append(costs)
                b,g,n=certificate11.compressed(h,d)
                table.append(dict(case=k,labels=name,width=d,units=len(h),bits=raw,breakpoints=n,beta=b,saving=g,percent=100*g/raw,hard=sum(0 in z for z in h),affordable=sum(z.get(0,10**9)<32768*d for z in h)))
    dump(target/'envelope.csv',table);write(target/'finite.json',json.dumps(certificate11.audit()))
    print(max(v['percent']for v in table));sync()
if __name__=='__main__':run()
