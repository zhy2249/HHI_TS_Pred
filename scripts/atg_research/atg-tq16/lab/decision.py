from pricing import *
import ctypes as ct
lib=ct.CDLL(str(root/'lab/loss.so'));vp=ct.c_void_p;c=ct.c_int
lib.minimize.restype=lib.charge.restype=None
lib.minimize.argtypes=[c,c]+[vp]*8+[c,ct.c_double,c]+[vp]*3
lib.coset.argtypes=lib.minimize.argtypes+[c];lib.coset.restype=None
lib.charge.argtypes=[c,c]+[vp]*8
F=lambda x:np.ascontiguousarray(x,'f8')
I=lambda x:np.ascontiguousarray(x,'i4')
def addr(*args):
 assert all(x.flags.c_contiguous for x in args)
 return [u.ctypes.data for u in args]
pr=np.load(model/'price.npz');rate=F(pr['rate']);last=F(pr['last']);fees=F(pr['fee']);rate9=F(np.load(data/'rates9.npy'))
def setup(a,w,h):
 b=a[:,5];assert b.min()==b.max()
 return I(pool(a)),I(props(h,w)),scan(w,h),last[b[0],int(h).bit_length()-3,int(w).bit_length()-3,:w*h]
def solve(a,x,mts=1,rho=1,span=1,code=0):
 n,h,w=x.shape;j=I(x);step0=F(step(a));weight=F(w*h/1024/lam(a))
 idx,p,s,end=setup(a,w,h)
 m=np.empty((n,4,h,w),'i4');v=np.empty_like(m);r=np.empty((n,4,4),'f8')
 fn=lib.coset if code else lib.minimize
 fn(n,w*h,*addr(j,step0,weight,idx,p,rate,end,s),mts,rho,span,*addr(m,v,r),*([code]if code else []))
 return m,v,r
def tariff(a,q):
 n,h,w=q.shape;idx,p,s,end=setup(a,w,h);f=I(q);t=np.empty((n,4),'f8')
 lib.charge(n,w*h,*addr(f,idx,p,s,rate,rate9,end,t))
 return t
def flags(a,m,l):
 # active flag is inferred from a tiered empirical model common to both designs
 c0=np.where(a[:,5,None],np.searchsorted([6,32],m),0)
 return fees[a[:,5,None],(a[:,4,None]>=30).astype(int),c0]*(l>=1)[:,:,None]
def geometry(h,w,t):
 if type(t) is tuple:return t
 return M(h)[t//10],M(w)[t%10]
def project(a,X,t,rho=1,span=1,code=0):
 n,h,w=X.shape;V,H=geometry(h,w,t)
 x=fwd(X,V,H)
 m,z,tr=solve(a,x,int(type(t)is tuple or t!=0),rho,span,code)
 A=inv(z,V,H)
 return x,m,z,tr,A
def verify(a,X,R,q,z,t=0):
 n,h,w=X.shape
 x,m,y,f,r=project(a,X,t,1,1)
 q0=tariff(a,q)
 for k in range(4):
  t0=tariff(a,m[:,k])
  assert np.allclose(t0[:,0],f[:,k,1]) and (t0[:,2]==k).all() and np.array_equal(t0[:,3],f[:,k,2])
  c=((x-y[:,k]).astype(float)**2).sum((1,2))*h*w/1024/lam(a)
  assert np.allclose(c+t0[:,0],f[:,k,0])
if __name__=='__main__':
 for a,X,R,q,z,*_ in chunks(6):
  for u in [0,1]:
   b=a[:,5]==u
   if b.any():verify(a[b],X[b],R[b],q[b],z[b])
 print('ok')
