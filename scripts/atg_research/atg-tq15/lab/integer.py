from gram import *
def iround(y,step):
 return np.sign(y)*((abs(y)+step//2)//step)
def make(i):
 ar=np.load(data/'g8.npz')
 rows=[]
 for a,p,r,q,e0,e,f in fields(point(i)):
  n=r.shape[1]*r.shape[2]
  if n<512:continue
  v=(q!=0).sum((1,2))*16>n
  if not v.any():continue
  a,p,r,q,e0,e,f=[x[v]for x in (a,p,r,q,e0,e,f)]
  X,lam,t=derivative(a,p,r,q);b=t*8;z=p+r
  h=np.pad(z,((0,0),(1,1),(1,1)),mode='edge')
  v0=h[:,:-2,1:-1]+h[:,2:,1:-1]-2*z
  m=iround(r.sum((1,2),keepdims=True),n)
  A=np.stack([np.clip(r,-b,b),np.clip(r-m,-b,b),*[np.clip(X[j],-b,b)for j in [4,5,6,11,10]],X[7]*t,X[1]*t,X[9],X[15]*t,X[8],X[3]*t,np.clip(v0,-b,b)],1).astype('i8')
  for k in range(len(a)):
   gate=int(a[k,8]*2+5);coef=np.rint(ar['g'+str(gate)]*4096).astype('i8')
   assert np.max(abs(A[k]))<=384 and np.max(abs(coef))<256
   Z=iround(coef@A[k].reshape(14,n),4096)
   # store only feature responses and sums, not sample planes
   g=(Z@np.stack([2*e0[k],2*e[k],2*f[k]]).reshape(3,n).T)
   costs=(g-(Z*Z).sum(1)[:,None])
   rows.append([a[k,0],n,gate,a[k,7],*costs.ravel(),int((Z[1]!=Z[2]).sum()),int((Z!=0).any(1).sum()),np.max(abs(Z))])
 z=np.array(rows,'i8').reshape(-1,16)
 np.savez_compressed(data/f'tariff{i}.npz',z=z)
 return i,len(z)
def eval0(i):
 x=np.load(data/f'tariff{i}.npz')['z']
 assert len(x)==int(float(next(t['n']for t in read(out/'paid.csv')if int(t['i'])==i)))
 a=x[:,4:13].reshape(-1,3,3)/(.57*2.**((x[:,3]+.25)/3))[:,None,None]
 c=1+(a[:,1,1]<a[:,2,1]);y=a[np.arange(len(a)),c];ref=a[:,0]
 f=lambda v:pct(i,np.sum(v))
 fresh=(y[:,1]-1)
 return dict(i=i,n=len(x),one=int((c==1).sum()),two=int((c==2).sum()),reference=f(ref[:,1]),paid=f(fresh),gross=f(y[:,1]),comp=f(fresh-ref[:,1]),test=f(y[:,2]-1),testdiff=f(y[:,2]-1-ref[:,2]),fee=pct(i,len(x)),touched=x[:,13].sum(),blank=int((x[:,13]==0).sum()),max=int(x[:,15].max(initial=0)),pixels=x[:,1].sum(),first=f(fresh*(x[:,0]==0)),a=f(a[:,1,1]),b=f(a[:,2,1]))
if __name__=='__main__':
 if 'make'in sys.argv:
  with ProcessPoolExecutor(3)as ex:list(ex.map(make,ids()))
 s=list(map(eval0,ids()));write('integer',s);agg=average(s,'integer_mean',[],list(s[0])[1:])
 for t in agg:print(t['split'],np.round([t[k]for k in ['reference','gross','paid','comp','test','testdiff','a','b']],7))
