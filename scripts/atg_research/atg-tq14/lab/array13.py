from dataset import *
import ctypes as ct
F=lambda v:np.ascontiguousarray(v,dtype=np.float64)
H=lambda v:np.ascontiguousarray(v,dtype=np.int32)
def ptr(*args):return [ct.c_void_p(x.ctypes.data)for x in args]
def load(i,view=0):
 if view==0 or i<6:
  x,o,l,w,d,p,I,ty,n=inp(i);u,e,j=coords(l)
  return x,o,l,w,d,p,I,ty,n,u,e,j
 t,a=old(i)
 p,W,H0,l,qp,I,sbt,ty,nst,scale,sh,nz=t.T
 w=W.astype(float)*H0/1024/(.57*2.**((qp+.25)/3))
 d=np.ldexp(scale.astype(float),-sh)
 j,q,s,y,dx,dy,sg=a.T
 m=(q+1)//2;tu=np.repeat(np.arange(len(nz)),nz)
 assert np.array_equal(y,center(q,d[tu]))
 u,e,k=coords(l)
 pos=e[tu]-l[tu]+j
 x=np.zeros(len(u));o=np.zeros(len(u),'i4');o[pos]=m*sg;x[pos]=sg*(y+(dx if view==1 else dy))
 return x,o,l,w,d,p,I,ty,W*H0,u,e,k
class Batch:
 def __init__(self,i,view=0,price='old',rho=1):
  x,o,l,w,d,p,I,ty,n,u,e,j=load(i,view)
  self.x=F(x);self.o=H(o);self.l=H(l);self.w=F(w);self.d=F(d);self.p=p;self.I=I;self.ty=ty;self.n=n
  self.i=i;self.bits=bits(i);self.u=u;self.e=e;self.j=j;self.view=view
  self.k=H(keys(o,l,u,j)+40*I[u])
  r=np.load(data/'exact.npy');assert r.shape==(320,16)
  if price=='iso':r=np.tile(np.mean(r.reshape(4,80,16),0),(4,1))
  if price in ('fixed','light','steep'):
   a={'fixed':3.0,'light':2.,'steep':4.}[price];r=np.tile([0]+[a+1.5*np.log2(m)for m in range(1,16)],(320,1))
  self.r=F(r*rho);self.args=ptr(self.l,self.x,self.o,self.w,self.d,self.k,self.r)
 def gain(self,a,b):return pct(self.i,(a-b).sum())
