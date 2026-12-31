"""Exhaust the sign changes of the 2-D support function after whitening."""
from gram import *
def angular(B):
 assert B.shape[1]==2
 x,y=B.T
 j=np.flatnonzero(x)
 j=j[np.argsort(-y[j]/x[j],kind="stable")]
 init=np.where(x,-np.sign(x),np.sign(y))@B
 totals=np.vstack([init,init+np.cumsum(2*np.sign(x[j,None])*B[j],axis=0)])
 v=totals[np.argmax((totals**2).sum(1))]
 assert np.isclose(abs(B@v).sum(),v@v,rtol=3.e-7,atol=1.e-9)
 return v
def exact(g,h,w):
 A=g.sum(0);m=solve(A,h.sum(0));r=h-vec(g,m)
 ev,U=np.linalg.eigh(A)
 U*=np.where(ev>max(0,ev.max()*1e-7),1/np.sqrt(ev.clip(min=1.e-18)),0.)
 B=r@U
 v=angular(B);u=U@v
 inc=(np.maximum(score(g,h,m+u),score(g,h,m-u))-score(g,h,m)).sum()
 assert np.isclose(inc,v@v,atol=1e-8)
 return inc
if __name__=='__main__':
 rng=np.random.default_rng(20261222)
 for n in range(1,14):
  signs=np.array(list(it.product([-1,1],repeat=n)))
  for _ in range(17):
   B=rng.integers(-3,4,(n,2)).astype(float)
   v=angular(B)
   assert v@v==np.max(((signs@B)**2).sum(1))
 rows=[]
 for spl in ['learn','select','eval']:
  hh,G,D,w,_=mix(ids(spl),[6,9])
  for k in [0,1,6,7,8,4]:
   c=cluster(hh,k)
   for j in [1,2]:
    for val in np.unique(c):
     t=c==val
     g=G[t];r=D[t,:,j];z=w[t]
     a=exact(g,r,z)
     _,_,_,v,b,x,y=pair(g,r,z);q=z.sum()
     assert x<=a+1.e-7 and a<=q*v+1.e-7
     rows.append(dict(split=spl,k=k,obs=j,cell=val,n=int(t.sum()),fixed=b,cost=q,limit=q*v,dual=x,exact=a,net=a-q,peruse=a/q))
 write('plane',rows)
 print('221 exhaustive checks')
 for s in ['learn','select','eval']:
  for j in [1,2]:
   t=[r for r in rows if r['k']==8 and r['split']==s and r['obs']==j]
   print(s,j,'per use',[(r['cell'],round(r['peruse'],3))for r in t],'positive',round(sum(max(0,r['net'])for r in t),6))
