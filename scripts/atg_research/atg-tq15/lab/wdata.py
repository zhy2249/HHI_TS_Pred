from dataset import *
class WBank:
 def __init__(self,i):
  z=np.load(data/f'wide{i}.npz')
  a=z['A'].astype('i8')
  ix,self.fr,w,h,self.qp,I,s,f,L,K,D,U,V,T,ib,nst,dc=a
  self.A=a;self.id=ix-1;self.i=i;self.n=len(ix[ix==1]) # replaced below
  self.j0=np.where(f==-1)[0];self.n=len(self.j0)
  self.s=s;self.F=f;self.K=K;self.L=L;self.u=U;self.v=V
  self.T=T;self.I=I;self.wh=w*h;self.w=w;self.h=h;self.dc=abs(dc)
  self.R=z['r']/32768;self.D=D/z['lam'];self.J=self.R+self.D
  self.tags=dict(S=s,par=U%2,carry=V//2%2,pair=V%4,mass=U%4,nz=K%4,km=(U-K)%4,tail=(U-V)//2%2,ps=s^((V//2%2)*2))
  self.base=self.min(np.where(f<=0,self.J,1e12))
  self.g=self.base[self.id]-self.J
  self.off=(f<0)
  # check every original also present in mode 0
  check=np.r_[False,(self.id[1:]!=self.id[:-1])]
  assert (self.min(np.where((f==0)&(self.J==self.J[self.j0][self.id]),0,1))==0).all()
  self.modes=np.stack([self.min(np.where(f==m,self.J,1e12))for m in range(9)],1)
  assert np.all(self.modes<1e12) and np.allclose(self.modes[:,0],self.base)
 def pc(self,z):return pct(self.i,z.sum())
 def min(self,v):return np.minimum.reduceat(v,self.j0,axis=0)
 def max(self,v):return np.maximum.reduceat(v,self.j0,axis=0)
 def choose(self,price):
  a=self.J+price;x=self.min(a);ix=np.arange(len(a));win=self.min(np.where(a==x[self.id],ix,len(ix)))
  return x,win
