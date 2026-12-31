"""Independent exhaustive scalar-label and signed-label checks. No stream operations."""
from chain import *
from arc import score
from extra import grid
from types import SimpleNamespace
def profile(x):
 # use direct parity sums, not transition lookup
 p=(abs(x)&1)
 l=np.zeros_like(p)
 for j in range(x.shape[1]):
  l[:,j]=(p[:,j+1::2].sum(1)&1)+2*(p[:,j+2::2].sum(1)&1)
 return l
def nominal(x,s,h):
 n=np.where(x,abs(x)*2-s%2,0);a=np.floor(h*n+.5);z=np.floor(h*(n+1)+.5)
 return np.sign(x)*np.minimum(32767,np.floor(a+(z-a)*(63//np.maximum(1,n))/1024))
def stateEnd(m):
 return np.sum(abs(m[:,::2]),axis=1)%2+2*(np.sum(abs(m[:,1::2]),axis=1)%2)
def target(v,b,l,scale,signs):
 r=0
 for j,x in enumerate(v.T):r=r+b.r[b.k[j]+80*l[:,j],abs(x)]
 return r
def variants(o):
 return np.array(list(it.product(*(sorted({0,1,2,int(a)})for a in o))))
def check14():
 rng=np.random.default_rng(145);ans=[];C=0
 ref=np.load(data/'banks.npz');tables=[empty,ref['J'],ref['R'],H(rng.integers(-8,9,len(empty)))]
 for dim in range(1,9):
  n=0;me=0;tests=0
  for step in range(18 if dim<=4 else 4):
   big=4 if dim<6 else 3
   o=rng.integers(0,big,dim);o[-1]=1+step%(big-1)
   scale=float([5,12.75,57,14.25][step%4])
   b=SimpleNamespace(x=F(rng.normal(size=dim)*scale*2),o=H(o),l=H([dim-1]),w=F([2/(scale**2)]),d=F([scale]),k=H(np.arange(dim)),r=F(rng.random((320,16))*4),view=0,I=H([step%2]),j=np.arange(dim),e=np.array([dim-1]),u=np.zeros(dim,int))
   b.args=ptr(b.l,b.x,b.o,b.w,b.d,b.k,b.r)
   bs=H(profile(o[None,:])[0]);old=(H(o),bs,None,None)
   cand=variants(o);valid=(cand[:,-1]!=0)&(stateEnd(cand)==stateEnd(o[None,:]))
   v=cand[valid];s=profile(v);n+=len(cand)
   price=target(v,b,s,scale,None);norm=nominal(v,s,scale)
   masks=[np.ones(len(v),bool)for _ in range(6)]
   for j in range(dim):
    q=v[:,j];k=j^2
    masks[1]&=(q>0)==(o[j]>0)
    if k<dim:
     masks[2]&=((q>0).astype(int)+(v[:,k]>0))==(int(o[j]>0)+int(o[k]>0))
     masks[3]&=q+v[:,k]==o[j]+o[k]
    else:
     masks[2]&=(q>0)==(o[j]>0);masks[3]&=q==o[j]
    masks[5]&=q==o[j]
   masks[4]=masks[2]&masks[3]
   for arr in tables:
    y=norm.copy()
    for j in range(dim):
     k=j^2
     if k>=dim:continue
     allow=(v[:,j]<=2)&(v[:,k]<=2)&(v[:,j]+v[:,k]>0)
     addr=144*int(b.I[0])+72*int(j==dim-1)+36*int(j%4<2)+12*v[:,j]+4*v[:,k]+2*(s[:,j]%2)+s[:,k]%2
     c=arr[addr[allow]]
     y[allow,j]=np.clip(norm[allow,j]+np.floor(np.abs(c)*scale/64+.5)*np.sign(c),np.where(v[allow,j],1,-32767),32767)
    # independently compare both signs on an axis and four at a split
    dists=np.zeros(len(y))
    for j in range(dim):
     k=j^2
     if k<j:continue
     if k>=dim:dists+=(abs(b.x[j])-y[:,j])**2;continue
     p0,q0=b.x[j],b.x[k];u,w=y[:,j],y[:,k]
     share=np.minimum((p0-u)**2+(q0-w)**2,(p0+u)**2+(q0+w)**2)
     separate=(abs(p0)-u)**2+(abs(q0)-w)**2
     dists+=np.where((v[:,j]*v[:,k])>0,separate,share)
    c=dists*b.w[0]+price
    for width in ([4] if dim<=4 else [4,8]):
     restricted=np.ones(len(v),bool)
     if dim>4 and width==4:restricted=(s[:,3]==bs[3])
     for lock in range(6):
      expected=c[masks[lock]&restricted].min()
      obs=wide(b,old,arr,width,lock,check=False)[0][0,0]
      me=max(me,abs(obs-expected));tests+=1
      assert abs(obs-expected)<1.e-7,(dim,step,lock,obs,expected)
  ans.append(dict(method='minplus',dim=dim,paths=n,tests=tests,worst=me))
 for dim in [3,4,5]:
  count=0;wd=0;errs=[]
  for rep in range(14):
   h=float([8.,14.25,57.,114.][rep%4]);o=rng.integers(0,3,dim);o[-1]=1
   X=F(rng.normal(size=dim)*2*h);W=F([2/h**2]);k=H(np.arange(dim));r=F(rng.random((320,16))*5)
   b=SimpleNamespace(l=H([dim-1]),x=X,w=W,d=F([h]),k=k,r=r)
   v=np.array(list(it.product(range(-2,3),repeat=dim)));count+=len(v)
   ok=(v[:,-1]!=0)&(stateEnd(v)==stateEnd(o[None,:]))
   if dim>4:ok&=(profile(v)[:,3]==profile(o[None,:])[0,3])
   v=v[ok];s=profile(v);y0=nominal(v,s,h)
   price=target(v,b,s,h,None);cost=price+W[0]*np.sum((X-y0)**2,1)
   U=grid(2)
   for turn in [-1,1]:
    x=v.copy()
    for lo in [0,1]:
     hi=lo+2
     if hi>=dim-1:continue
     for index,(a,c) in enumerate(U):
      z=(v[:,hi]==a)&(v[:,lo]==c);x[z,hi],x[z,lo]=U[(index+turn)%8]
    assert np.array_equal(stateEnd(v),stateEnd(x))and len(np.unique(x,axis=0))==len(x)
    y1=nominal(x,profile(x),h)
    opts=[(alpha,turn)for alpha in [0,1,2,4,8,12,16]];z=score(b,o,profile(o[None,:])[0],opts,3)
    for j,(alpha,d)in enumerate(opts):
     u=(16-alpha)*y0+alpha*y1;Y=np.sign(u)*np.floor((abs(u)+8)/16)
     g=cost.min()-(price+W[0]*np.sum((X-Y)**2,1)).min()
     err=abs(g-z[0,j,0]);errs.append(err)
     assert err<1.e-7,(dim,rep,alpha,turn,g,z[0,j,0])
  ans.append(dict(method='ring',dim=dim,paths=count,tests=len(errs),worst=max(errs)))
 return ans
if __name__=='__main__':
 z=check14();write('check',z);print(z[-1])
