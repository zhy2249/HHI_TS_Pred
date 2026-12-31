from orient7 import *
def rankb(a,c):
 n=len(a);base=residual(a,c);v=base.copy();q=base.copy();u=base.copy();r=base.copy()
 for j in range(1,5):
    p=np.flatnonzero(a[:,5]==j);b=c[p,:1<<j];ii=np.arange(len(p));w=a[p,11];l=a[p,10];z=np.arange(1<<j)
    t=(b<b[ii,w,None]).sum(1)+((b==b[ii,w,None])&(z<w[:,None])).sum(1)
    flip=1<<(j-1-np.arange(j));labels=(z[None,:]&flip[:,None])!=0
    bits=(flip[None,:]&w[:,None])!=0
    wgt=np.array([np.array([*([3]*k),*([1]*(j-k))])@labels for k in range(j+1)])
    code=np.argsort(wgt,axis=1,kind='stable');v[p]=code[l,t];u[p]=code[0,t]
    branch=np.zeros(len(p),'i4');mask=np.zeros(len(p),'i4')
    for i in range(j):
        valid=np.where(((z^w[:,None])&mask[:,None])==0,b,10**7)
        best=np.argmin(valid,1)
        margins=np.stack([np.min(np.where(((z^best[:,None])&h)!=0,valid,10**7),1)for h in flip],1)
        margins[(mask[:,None]&flip)!=0]=-1
        g=flip[margins.argmax(1)]
        branch=branch*2+(((best^w)&g)!=0)
        mask|=g
    q[p]=branch
    # reliability by multiplicative comparison of rankings within the two magnitude channels
    lgt=flip[None,:]>=1<<(j-l[:,None]);use=np.zeros_like(bits);branch=np.zeros(len(p),'i4');mask*=0
    for i in range(j):
        valid=np.where(((z^w[:,None])&mask[:,None])==0,b,10**7)
        best=np.argmin(valid,1)
        margins=np.stack([np.min(np.where(((z^best[:,None])&h)!=0,valid,10**7),1)for h in flip],1)
        margins[((mask[:,None]&flip)!=0)|(lgt!=(i<l[:,None]))]=-1
        g=flip[margins.argmax(1)]
        branch=branch*2+(((best^w)&g)!=0);mask|=g
    r[p]=branch
 return dict(shell=v,same=u,adaptive=q,within=r)
def alt(k):
 z=prepare(k);a,x,idx,base,g,d,j,p,w,r=z;g,d,j=[a.astype('f4')for a in (g,d,j)]
 c=scores(z,x[:,0]);h,r0=cost(a,residual(a,c))
 res=[];den=rawinfo(k)['bits']
 def rec(name,v):
    v1,err=cost(a,v)
    res.append(dict(k=k,mode=name,bits=den,eq=100*(h-v1).sum()/den,**{'g'+str(i):float(q)for i,q in enumerate((h-v1)*100/den)}))
 for name,v in rankb(a,c).items():rec(name,v)
 for aa,bb,cc in [(1,1,0),(1,.75,-.25),(1,1.25,0),(1,1.5,0),(1,2,0),(1,1,.5),(1,1,-.5),(1,1.25,.25),(1,1.25,-.25),(1.5,1.5,0),(2,2,0),(1.5,1,0),(.75,1,0),(.5,1,0),(.5,.5,.5),(1,1,1),(1,2,1),(0,1,1),(0,1,0)]:
    t=aa*g+bb*d+cc*j
    t=(np.sign(t)*np.floor((abs(t)+1)/2)).astype('i4')
    v=residual(a,scores(z,t));rec(f'{aa}_{bb}_{cc}',v)
    if aa==1 and bb==1 and cc==0:assert abs(res[-1]['eq'])<1e-6
 for i in [1,2,3,4,5,6,7,8]:
    t=x[:,0];v=(a[:,9]+3)//6
    # tiny opposite multipliers via concave magnitude price
    g0=np.maximum(0,5-i);q=np.minimum(1<<np.maximum(0,v[idx]-g0),1024)
    b=c.copy()
    for j0 in range(16):
        dif=abs(r[:,j0]-t);b[:,j0]=np.add.reduceat(dif+np.minimum(dif,q)*(1 if i<6 else i-4),base)
    rec('clip'+str(i),residual(a,b))
 return res
if __name__=='__main__':
 with cf.ProcessPoolExecutor(5)as pool:ds=list(pool.map(alt,dev7+learn))
 write('ranking.csv',sum(ds,[]))
 for z in zip(*ds):
    print(z[0]['mode'],np.round([np.mean([q['eq']for q in z[5:]]),np.mean([q['eq']for q in z[:5]])]+[q['eq']for q in z[:5]],4))
