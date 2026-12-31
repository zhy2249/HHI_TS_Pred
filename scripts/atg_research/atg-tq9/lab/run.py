from base import *
import ctypes as ct
dll=ct.CDLL(str(R/'lab/line.so'));fun=dll.search
fun.restype=None;fun.argtypes=[ct.c_int]+[ct.c_void_p]*10+[ct.c_int]+[ct.c_double]*4+[ct.c_void_p]*3+[ct.c_int]*3+[ct.c_void_p,ct.c_int]
def F(x):return np.ascontiguousarray(x,'f8')
def H(x):return np.ascontiguousarray(x,'i4')
def ptr(*args):return [ct.c_void_p(x.ctypes.data)for x in args]
def center(m,a,d,delta):
 n=np.where(m>0,2*m-a%2,0);v=np.floor(n*d+.5);y=np.floor((n+1)*d+.5)
 t=np.where(n>0,63//np.maximum(n,1),0)+delta[np.where(n<=64,n,0)]
 return np.clip(np.floor(v+t*(y-v)/1024),0,32767)
def table(par=()):
 ar=np.zeros(65,'i4');ar[1:len(par)+1]=par;return ar
class Batch:
 def __init__(self,i):
  x,o,l,w,s,h,p,I,ty,n,u,e,j,k,d=props(i)
  self.i=i;self.info=rows[i];self.B=int(rows[i]['whole_bits']);self.l=H(l);self.x=F(x);self.o=H(o)
  self.w=F(w);self.d=F(d);self.k=H(keys(o,u,j,k,n,I));self.u=u;self.e=e;self.p=p;self.I=I;self.ty=ty;self.n=n
  qmap={40:26214,45:23302,51:20560,57:18396,64:16384,72:14564,80:13107,90:11651,102:10280}
  self.q=F(np.ldexp(np.array([qmap[int(t)] for t in s],float),h-20))
  self.r=np.load(B/'rates.npy',allow_pickle=False)
  self.flat=np.tile([0]+[2+2*(m.bit_length()-1)for m in range(1,16)],(80,1)).astype(float)
  self.smooth=np.tile([0]+[3+1.25*np.log2(m) for m in range(1,16)],(80,1)).astype(float)
  self.conditional=np.load(B/'condition.npy') if (B/'condition.npy').exists() else None
  self.occ=np.load(B/'exact.npy') if (B/'exact.npy').exists() else None
  self.args=ptr(self.l,self.x,self.o,self.w,self.d,self.q,self.k)
  assert max(l)<1024 and min(d)>=1 and max(abs(x)/d[u])<2000
 def solve(self,g=C,par=(),style=0,bias=0.,near=1.5,rho=1.,trust=0.,rate='r',trace=False,launch=None,variant=0,alt=C,tail=None,dc=None):
  tr=H(list(map(int,(g if len(g)==12 else g+g[:4])+(alt if len(alt)==12 else alt+alt[:4]))));v=np.concatenate([table(par),table(par if launch is None else launch)]);out=np.empty((len(self.l),4));m=np.empty(len(self.x)if trace else 0,'i4');s=np.empty_like(m)
  if dc is not None:v=np.concatenate([v]+[table(row)for row in dc])
  rr=getattr(self,rate);assert rr.flags.c_contiguous and rr.dtype==np.float64
  fun(len(self.l),*self.args,*ptr(rr,tr,v),style,bias,near,rho,trust,*ptr(out,m,s),int(trace),2 if len(rr)>80 else 0,variant,None if tail is None else tail.ctypes.data,int(dc is not None))
  assert np.all(out[:,0]<1e80)
  if not trace:return out
  assert np.array_equal(s[self.e],np.zeros_like(self.e)) and np.all(m[self.e]>0)
  ord=np.arange(len(s));j=ord-(self.e-self.l)[self.u];first=ord==self.e[self.u]
  ch=[np.zeros_like(first),first,m>=3,(m==1)&first,j==1,(j>0)&(j%16==0),ord==self.e[self.u]-1,m>=2,(j<=3)&(j>0),np.zeros_like(first)][variant]
  dg=tr[12*ch+4*np.where(m==0,0,2-m%2)+s];ii=np.ones(len(m),bool);ii[self.e]=False
  if variant==9:dg=np.where((j==1)&(dg==2),0,dg)
  assert np.array_equal(dg[1:][ii[:-1]],s[:-1][ii[:-1]])
  z=center(m,s,self.d[self.u],v[:65]);z[self.e]=center(m[self.e],s[self.e],self.d,v[65:130])
  if dc is not None:
   for bit in range(4):
    a=(self.e-self.l)[self.l>0];a=a[s[a]==bit]
    z[a]=center(m[a],s[a],self.d[self.u[a]],table(dc[bit]))
  dist=self.w*np.add.reduceat((abs(self.x)-z)**2,self.e-self.l)
  assert np.allclose(dist+out[:,1],out[:,0],atol=1e-7)
  return out,m,s,z
 def gain(self,a,b):return (a[:,0]-b[:,0]).sum()*100/self.B
if __name__=='__main__':
 for i in ids('learn')[1:3]:
  b=Batch(i);o,m,s,z=b.solve(trace=True);orig,mo,so,zo=b.solve(style=3,trace=True)
  print(b.info,b.gain(orig,o),b.gain(b.solve(style=1),o))
  for a in range(1,7):
   k=2*m-s%2;f=(m>0)&(k==a);u=b.u[f];d=b.d[u];wt=b.w[u]*d*d
   print(a,len(d),round(np.average((abs(b.x[f])-z[f])/d,weights=wt),4))
