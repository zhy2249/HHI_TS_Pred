import lift7 as l
from lift7 import *
pairs=[[0,1],[2,3],[4,5],[6,7],[8,10],[9,11]]
def make(x,y,pattern):
 b,t=stage(y);a=[]
 for k,c in enumerate(pattern):
    for i,j in pairs[2*k:2*k+2]:
        z1=x[:,i].astype('i4');z2=x[:,j].astype('i4');r1=x[:,i+12].astype('i4');r2=x[:,j+12].astype('i4')
        s=z1+z2;d=z1-z2
        def quant(z,u=0):
            p=np.maximum(b-u,0)
            return np.sign(z)*np.minimum(7,(abs(z)+(1<<p)//2)>>p)
        if c=='a':addr=quant(z1,1)*15+quant(z2,1)
        if c=='b':addr=quant(z1)*15+quant(z2)
        if c=='c':addr=quant(s,1)*15+quant(r1+r2,1)
        if c=='d':addr=quant(s)*15+quant(x[:,24].astype('i4'),1)
        if c=='e':addr=quant(s,1)*15+quant(r1+r2+2*x[:,24].astype('i4'),1)
        if c=='f':addr=quant(s,1)*15+quant(d)
        if c=='g':addr=quant(z1,2)*15+quant(z2,2)
        if c=='h':addr=quant(s)*15+quant(r1+r2)
        a.append(addr)
 return np.stack(a,1)
l.gen=make
def testaxis(task):
 k,p=task
 rng=np.random.default_rng(173);v=l.fit(train,p,k)
 scores=[]
 for x,y,w in devdata:scores.append(l.ev((x,y,w),p,k,v))
 scores=np.stack(scores)
 rows=[];np.save(f/'model'/('axis_'+p+'_'+k+'.npy'),v)
 for b,inp in zip([0,.25,.5],scores.transpose(1,0,2)):
    a=inp.mean(0);rows.append(dict(pat=p,key=k,beta=b,pre=a[0],pf=a[1],eq=a[2],post=a[3],**{k0:v0 for k0,v0 in zip(dev7,inp[:,2])}))
 print(p,k,np.round(scores.mean(0)[:,2:].ravel(),4),flush=True)
 return rows
if __name__=='__main__':
 rng=np.random.default_rng(528);devdata=[]
 for k in dev7:
    x,y,r=read(k);ii=rng.integers(len(x),size=220000)
    devdata.append((x[ii],y[ii],len(x)/r/len(ii)))
 train=trainset(175000)
 tasks=[('ISG',p)for p in ['a','b','c','d','e','f','g','h','aa','bb','ab','ba','cc','dd','ff','gg','aaa','abb','bbb','fff','ccc','abc']]
 with cf.ProcessPoolExecutor(6)as pool:ds=list(pool.map(testaxis,tasks))
 write('axis.csv',sum(ds,[]))
