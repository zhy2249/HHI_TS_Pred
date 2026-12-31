from array13 import *
def coords4(l):
 u,e,j=coords(l)
 i=np.arange(len(j));b=i-j+j//4*4
 same=(j^2)<=l[u];peer=np.where(same,i+(j^2)-j,i)
 full=(j//4<l[u]//4)&(j//4*4+3<=l[u])
 return u,e,j,peer,same,full
def state(o,l,u,e,j):
 m=abs(o);a=np.r_[0,np.cumsum((j%2==0)*(m%2))];b=np.r_[0,np.cumsum((j%2==1)*(m%2))]
 s=(a[e[u]+1]-a[1:])%2;t=(b[e[u]+1]-b[1:])%2
 return np.where(j%2==0,t+2*s,s+2*t)
def basepath(b):
 # independent exact scalar reference restricted only by a finite candidate interval
 import ctypes as ct
 arg=[ct.c_void_p(x.ctypes.data)for x in (b.l,b.x,b.o,b.w,b.d,b.k,b.r)]
 t=np.zeros((len(b.o),2),'i4');z=np.zeros((len(b.l),22))
 fn=ct.CDLL(str(root/'lab/lift.so')).solve;fn.restype=None
 h=np.full(len(b.l),-1,'i4')
 fn(len(z),*arg,int(b.view>0),0,1,0,0,0,0,ct.c_double(0.),4,ct.c_void_p(z.ctypes.data),ct.c_void_p(t.ctypes.data),ct.c_void_p(h.ctypes.data))
 s,m=t.T
 assert np.array_equal(s,state(m,b.l,b.u,b.e,b.j))
 n=np.where(m>0,2*m-s%2,0);y=center(n,b.d[b.u]);r=fees(b,s,m)
 assert np.allclose(np.add.reduceat(r+b.w[b.u]*(abs(b.x)-y)**2,b.e-b.l),z[:,:8].min(1))
 return m,s,y,r
def fees(b,s,m):
 return b.r[b.k+80*s,np.minimum(15,m)]+2*np.log2(np.maximum(m,15)/15.)
def get(b,kind):
 if kind=='old':
  m=abs(b.o);s=state(m,b.l,b.u,b.e,b.j);y=center(np.where(m>0,2*m-s%2,0),b.d[b.u]);return m,s,y,fees(b,s,m)
 return basepath(b)
def one(i):
 z=[]
 for view,kind in [(0,'old'),(0,'best')]+([(1,'old')]if i>=6 else []):
  b=Batch(i,view);m,s,y,r=get(b,kind);u,e,j,k,p,full=coords4(b.l)
  # whole four-positions, no endpoint or partial unit excluded in class option 1
  m2=np.where(p,m[k],0);a=s%2;t=s[k]%2;sg=np.sign(b.o if kind=='old'else b.x)
  q=m+m2
  E=np.minimum(q,8);h=b.d[u];w=b.w[u]*100/b.bits
  n=np.where(m>0,2*m-a,0)
  d=b.x*sg-y
  if view:
   post=load(i,2)[0]*sg-y
  else:post=d
  # Conditional mean deviation in units of nominal step. Full pairs exclude incomplete pair.
  for shape in range(3):
   valid=p& (m>0)& (q<=7)
   if shape==0:valid &= full
   if shape==1:valid &= j==b.l[u]
   code=(((m*8+m2)*2+a)*2+t)
   W,B,C,N=[np.bincount(code[valid],v[valid],minlength=256)for v in (w*h*h,w*h*d,w*h*post,np.ones(len(u)))]
   for v in np.flatnonzero(N):
    z.append(dict(i=i,view=view,kind=kind,shape=shape,code=v,m=v//32,peer=(v//4)%8,a=(v//2)%2,b=v%2,count=N[v],mass=W[v],B=B[v],C=C[v]))
 return z
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(one,list(range(4))+ids('learn')))
 z=sum(r,[]);write('proto',z)
 for lab,view,mode in [('short',0,'best'),('learn',0,'best'),('learn',1,'old')]:
  a=[x for x in z if (x['i']<6)==(lab=='short')and x['view']==view and x['kind']==mode and x['shape']==2]
  print(lab,view,mode)
  for s,t in [(1,0),(1,1),(2,0),(2,1),(1,2),(2,2),(3,0),(3,1)]:
   p=[x for x in a if x['m']==s and x['peer']==t]
   d=[]
   for phase in range(2):
    u=[x for x in p if x['a']==phase];w=sum(q['mass']for q in u)
    d.append([w/(4 if lab=='short' else 12),sum(x['B']for x in u)/(w+1e-10),sum(x['C']for x in u)/(w+1e-10)])
   print(s,t,np.round(np.array(d).flatten(),4))
