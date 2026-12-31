from report import *
def cross(i):
 b=Batch(i);fl=np.load(B/f's{i}.npz');h=fl['t'];z=fl['z'];u=b.u;f=fl['loss']
 x=b.x;sign=np.sign(b.o);ix=np.arange(len(u))-b.e[u]+b.l[u];r=(np.cumsum(b.n)-b.n)[u]+ix
 orig,m,s,y=b.solve(style=3,rate='occ',trace=True)
 assert np.array_equal(y,np.abs(z[r,1]))and np.array_equal(z[r,0],b.o)and np.array_equal(z[r,2],x)
 # signed fixed, same word, no sign optimization for the diagnostic
 pts=[]
 for name,rule in [('B',MAIN),('A',A)]:
  v=replace(rule,style=3,rate='occ',trace=True)
  t=b.solve(**v)[3];d=b.w*np.add.reduceat((t-y)*(2*x*sign-y-t),b.e-b.l)*100/b.B
  for key,mask in [('all',h[:,0]>=0),('inter',b.I==0),('intra',b.I>0),('first',h[:,0]==0),('other',h[:,0]!=0),('ibc',h[:,12]==1),('mts0',h[:,15]==0),('mtsOther',h[:,15]!=0)]:
   pts.append(dict(i=i,name=name,sub=key,tu=mask.sum(),eq=d[mask].sum(),base=100*np.sum(b.w[mask]*b.d[mask]**2)/b.B))
 a,j,vi,wt,da,ra=f.T;a=a.astype(int);j=j.astype(int);where=(b.e-b.l)[a]+j
 assert np.all(b.o[where]!=0)
 # deleting j flips the first phase on every other subsequent visit iff odd
 lengths=j+1;k=np.repeat(np.arange(len(j)),lengths);off=np.arange(len(k))-(np.cumsum(lengths)-lengths)[k];positions=where[k]-off
 m0=m[positions];m1=np.where(off==0,0,m0);s0=s[positions];s1=s0^np.where((m[where[k]]%2==0)|(off==0),0,2-off%2)
 d0=y[positions];d1=center(m1,s1,b.d[a[k]],table())
 xx=x[positions]*sign[positions]
 reduc=lambda y:np.add.reduceat(y,np.cumsum(lengths)-lengths)
 dp=reduc((d1-d0)*(d1+d0-2*xx))*b.w[a]
 # fixed covariates as in the objective
 price=lambda m,s:b.occ[b.k[positions]+80*s,m.clip(0,15)]+2*np.log2(np.maximum(15,m)/15)
 rp=reduc(price(m1,s1)-price(m0,s0))
 mp=np.zeros_like(m1);mp[off==0]=1
 def one(mask,tag):
  W=wt[mask].sum()
  def mean(v):return (np.sum(v[mask]*wt[mask])/W if W else '')
  def med(v):
   if not W:return ''
   d=np.where(mask)[0];t=d[np.argsort(v[d])];return v[t[np.searchsorted(np.cumsum(wt[t]),W/2)]]
  penalty=(dp+rp<0)*(da+ra)
  return dict(i=i,tag=tag,n=int(mask.sum()),weight=W,madD=med(abs(dp-da)),madR=med(abs(rp-ra)),madJ=med(abs(dp+rp-da-ra)),wrong=mean((dp+rp<0)!=(da+ra<0)),selected=mean(dp+rp<0),win=mean(da+ra<0),wrongfee=mean((da+rp<0)!=(da+ra<0)),sign=mean((dp+ra<0)!=(da+ra<0)),pred=mean(np.minimum(dp+rp,0)),ifpicked=mean(penalty))
 return pts,[one(np.ones(len(a),bool),'all'),one(j==0,'dc'),one(j>0,'ac'),one(abs(da+ra)<1,'near')],np.array([dp,rp,da,ra,wt])
if __name__=='__main__':
 z=[cross(i)for i in range(6)]
 write('signed',sum([t[0]for t in z],[]));write('risk',sum([t[1]for t in z],[]));v=np.hstack([t[2]for t in z]);w=v[-1]
 print(len(w),w.sum(),np.average((v[0]+v[1]<0)!=(v[2]+v[3]<0),weights=w))
 for i in range(4):
  u=abs((v[0]-v[2],v[1]-v[3],v[0]+v[1]-v[2]-v[3],v[2]+v[3])[i]);k=np.argsort(u)
  print(u[k[np.searchsorted(np.cumsum(w[k]),w.sum()/2)]])
