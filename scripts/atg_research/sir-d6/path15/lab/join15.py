from basis15 import *
from time import monotonic
def quad(A,X):
 return np.einsum('ni,nij,nj->n',X,A,X)
def stable(M):
 # weak scale-equivariant penalty plus a training-only floor for nearly invisible IDs
 i=np.arange(M.shape[-1]);d=M[:,i,i]
 R=M.copy()
 R[:,i,i]+=0.003*d+0.00005*d.mean(axis=0)+1.e-13
 return R
class Metric:
 def __init__(self,x,R):
  self.R=R; self.x=x;self.n,self.d=x.shape
  self.t=np.einsum('nij,nj->ni',R,x)
  self.floor=np.einsum('ni,ni->n',self.t,x)
 def table(self,y):
  out=self.R.reshape(self.n,-1)@np.einsum('ni,nj->nij',y,y).reshape(len(y),-1).T
  out-=2*(self.t@y.T)
  return np.maximum(out+self.floor[:,None],0.)
 def plant(self,n):
  z=self.table(self.x)
  first=z.sum(axis=0).argmin();e=z[:,first].copy()
  idx=[first];e[first]=0.
  for j in range(1,n):
   h=e.argmax()
   assert e[h]>0
   idx.append(h)
   np.minimum(e,z[:,h],out=e);e[h]=0.
  return idx
 def aggregate(self,sel,K):
  A=np.empty((K,self.d,self.d));f=np.empty((K,self.d))
  ix=np.argsort(sel,kind='stable');starts=np.r_[0,np.cumsum(np.bincount(sel,minlength=K))]
  for j in range(K):
   use=ix[starts[j]:starts[j+1]]
   if not len(use):A[j]=np.eye(self.d)*1.e-12;f[j]=0.
   else:A[j]=self.R[use].sum(axis=0);f[j]=self.t[use].sum(axis=0)
  return A,f

def power(x):return np.clip(np.ceil(np.log2(np.maximum(1.,np.max(abs(x),axis=1)/127.))),0,4).astype('i')
def coord(A,f,k,x,alpha,bias,rounds=2):
 rows=np.arange(len(x));g=np.einsum('kij,kj->ki',A,x)-f
 # Alternating eight-bit read and legal gate/write pairs with a common per-row exponent
 for turn in range(rounds):
  fac=(1<<k)
  for i in range(16):
   dx=np.clip(np.rint((x[:,i]-g[:,i]/A[:,i,i])/fac),-127,127)*fac-x[:,i]
   x[:,i]+=dx;g+=A[:,i]*dx[:,None]
  for sy in [16,48]:
   for i in range(sy,sy+16):
    j=i+16
    a=bias[None,:]-x[:,i,None];b=alpha[None,:]-x[:,j,None]
    d=(A[:,i,i,None]*a+2*g[:,i,None])*a+(A[:,j,j,None]*b+2*g[:,j,None]+2*A[:,i,j,None]*a)*b
    q=np.argmin(d,axis=1);da=a[rows,q];db=b[rows,q]
    x[:,i]=bias[q];x[:,j]=alpha[q]
    g+=A[:,i]*da[:,None]+A[:,j]*db[:,None]
 return x
def collapse(A,f,y,alpha,bias):
 def val(x):return quad(A,x)-2*np.einsum('ki,ki->k',f,x)
 z=np.linalg.solve(A,f[:,:,None])[:,:,0]
 start=np.zeros_like(z);k=power(z[:,:16]);scale=(1<<k)[:,None]
 start[:,:16]=np.clip(np.rint(z[:,:16]/scale),-127,127)*scale
 for u in [16,48]:
  for j in range(u,u+16):
   i=j+16
   a=bias[None,:]-z[:,j,None];b=alpha[None,:]-z[:,i,None]
   d=A[:,j,j,None]*a*a+A[:,i,i,None]*b*b+2*A[:,i,j,None]*b*a
   q=np.argmin(d,axis=1);start[:,j]=bias[q];start[:,i]=alpha[q]
 start=coord(A,f,k,start,alpha,bias)
 x=y.copy();orig=val(x)
 prev=coord(A,f,power(y[:,:16]),y.copy(),alpha,bias)
 cand=np.where((val(start)<val(prev))[:,None],start,prev)
 return np.where((val(cand)<orig-1e-10)[:,None],cand,x)
def encode(x,alpha,bias):
 k=power(x[:,:16]);d=(x[:,:16]/(1<<k)[:,None]).astype(np.int8)
 assert np.array_equal(x[:,:16],d*(1<<k)[:,None])
 def unpack(s):
  delta=(x[:,s:s+16,None]-bias)**2+(x[:,s+16:s+32,None]-alpha)**2
  v=delta.argmin(axis=-1).astype('u1');assert delta.min(axis=-1).max()==0
  return v
 return k,d,np.stack([unpack(i)for i in [16,48]],axis=1)
def expanded(z,which,root=None):
 b,cmap,stop,state,terms,exp,alpha,bias,w=readold()
 x,label=z;h,d,pair=encode(x,alpha,bias)
 d0=d[label];a=b.copy()
 exp[1536:2960]=h[label]
 a[:1528]=exp[::2]+16*exp[1::2]
 a[1528+16*1536:1528+16*2960]=d0.reshape(-1).view('u1')
 keep=np.stack((np.ones(N,bool),~stop),axis=1)
 a[50440:85352]=pair[label][keep].ravel()
 if root is None:root=work15
 dump(root/(which+'.dat'),a.tobytes())
 # compact section, entire row assignment including the legal y cases
 shape=np.array([len(x),len(label)],dtype='<u2')
 dump(root/(which+'.pool'),shape.tobytes()+label.astype('u1'if len(x)<=256 else '<u2').tobytes()+h.astype('u1').tobytes()+d.tobytes()+pair.tobytes())
 return len(x)*49+len(label)*(1 if len(x)<=256 else 2)
def fit(M,which='J',steps=5,groups=(64,128,256,512)):
 b,cmap,stop,state,terms,exp,alpha,bias,w=readold()
 if which in ('J','K'):R=M
 elif which=='S':
  R=M.copy();R[:,:16,16:]=0;R[:,16:,:16]=0
 elif which=='U':
  d=np.arange(D);R=np.zeros_like(M);R[:,d,d]=M[:,d,d]
 elif which=='N':
  d=np.arange(D);R=np.zeros_like(M);R[:,d,d]=M[:,d,d].mean(axis=0)
 else:raise ValueError(which)
 model=Metric(w,stable(R));start=monotonic();initial=model.plant(max(groups))
 rows=[]
 for K0 in groups:
  xp=w[initial[:K0]].copy()
  prev=math.inf
  for it in range(1+steps):
   ref=model.table(xp);lab=ref.argmin(axis=1);loss=ref.min(axis=1).sum()
   assert loss<=prev*(1+1e-7)
   diff=xp[lab]-w
   out=dict(type=which,K=K0,step=it,training=loss,joint=quad(M,diff).sum(),read=quad(M[:,:16,:16],diff[:,:16]).sum(),write=quad(M[:,16:,16:],diff[:,16:]).sum(),changed=int(np.any(abs(diff)>0,axis=1).sum()),used=len(set(lab)))
   out['cross']=out['joint']-out['read']-out['write'];rows.append(out)
   if it==steps:break
   A,f=model.aggregate(lab,K0);prev=loss;xp=collapse(A,f,xp,alpha,bias)
  stored=expanded((xp,lab),which+str(K0))
  print(which,K0,stored,round(out['joint'],4),round(out['cross'],4),round(monotonic()-start,3),flush=True)
 save15('learn_'+which,rows)
if __name__=='__main__':
 M,V,n=data()
 for which in sys.argv[1:]:fit(M,which,5,(64,128,256,512)if which=='J'else (256,))
