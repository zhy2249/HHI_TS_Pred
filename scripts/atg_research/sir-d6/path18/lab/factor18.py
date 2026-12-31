from eighteen import *
from basis15 import data,readold,dump
from join15 import quad,Metric,stable
import numpy as np,time
# source addresses from Arc384
def split4(x,off=7):
 return np.stack([x&15,x>>4],axis=-1).reshape(len(x),-1).astype(int)-off
def join4(x,off=7):
 assert np.all((x+off>=0)&(x+off<16)) and np.all(x==np.rint(x))
 return (off+x[:,::2]+16*(off+x[:,1::2])).astype('u1')
class Parts:
 def __init__(self):
  f=work15/'Arc384.dat'
  assert sha(f)=='bb060234d6279ead74ea356633411ea08fe826f8847f68e9714562394020e164'
  self.buf=np.fromfile(f,'u1')
  self.ix=self.buf[:3072].view('<u2')
  self.terms=self.buf[3072:10400].reshape(916,8)
  self.A=self.buf[10400:13248].view('<u2')
  self.slot=self.A&511
  self.T=self.buf[13248:34752].reshape(384,56)
  self.read=self.T[:,:8]
  self.prior=self.T[:,8:24]
  self.wr=self.T[:,24:].reshape(768,16)
  self.e=self.buf[34752:34800]
  self.plus=self.buf[34800:36336].view('i1').reshape(96,16)
  self.code=self.buf[36352:39424].reshape(384,8)
  self.lift=self.buf[39424:43648]
  self.move=self.buf[43648:].view('i1').reshape(144,16)
  self.rpow=np.zeros(384,int);self.ppow=np.zeros(384,int)
  self.rpow[self.slot]=(self.A>>9)&15;self.ppow[self.slot]=self.A>>13
  assert np.array_equal(self.A,self.slot+(self.rpow[self.slot]<<9)+(self.ppow[self.slot]<<13))
 def input(self):
  return split4(self.terms)[self.ix&1023]*(1<<(self.ix>>10).astype(int))[:,None]
 def save(self,f):
  dump(work18/(f+'.dat'),self.buf.tobytes())

def collapse(M,lab,k):
 a=np.zeros((k,)+M.shape[1:])
 np.add.at(a,lab,M)
 return a
def cond(X,R,K,project,reps=5):
 # deterministic farthest-first initialization, then metric-weighted alternation
 cost=Metric(X,stable(R))
 z=cost.plant(K)
 code,Y=project(cost.R[z],cost.t[z],X[z])
 row=np.arange(len(X));prev=np.inf
 for it in range(reps+1):
  full=cost.table(Y);lab=full.argmin(1);score=full[row,lab].sum()
  assert score<=prev*(1.+1.e-5)+1.e-7,(score,prev)
  if it==reps:break
  H,r=cost.aggregate(lab,K)
  c,p=project(H,r,Y)
  d=p-Y
  better=quad(H,d)+2*np.einsum('ij,ij->i',np.einsum('ijk,ik->ij',H,Y)-r,d)<0
  Y[better]=p[better];code[better]=c[better]
  prev=score
 fail=quad(R,X-Y[lab])
 return lab,code,Y,fail
def pair_project(bias,alpha):
 def proj(H,r,old):
  Q=np.linalg.solve(H,r[:,:,None])[:,:,0]
  def descend(x,loops):
   x=x.copy();n=len(x);g=np.einsum('nij,nj->ni',H,x)-r
   out=np.zeros((n,16),'u1');rows=np.arange(n)
   for turn in range(loops):
    for i in range(16):
     j=i+16
     a=bias[None,:]-x[:,i,None];b=alpha[None,:]-x[:,j,None]
     det=a*(H[:,i,i,None]*a+2*g[:,i,None])+b*(H[:,j,j,None]*b+2*g[:,j,None])+2*H[:,i,j,None]*a*b
     q=det.argmin(1);da=a[rows,q];db=b[rows,q]
     g+=H[:,i]*da[:,None]+H[:,j]*db[:,None];x[:,i]=bias[q];x[:,j]=alpha[q]
     out[:,i]=q
   return out,x,quad(H,x)-2*np.einsum('ni,ni->n',r,x)
  code,x,cost=descend(old,2)
  c,p,z=descend(Q,2)
  return np.where((z<cost)[:,None],c,code),np.where((z<cost)[:,None],p,x)
 return proj
def scalar_project(unit,low,high):
 def best(H,r,old):
  Q=np.linalg.solve(H,r[:,:,None])[:,:,0];n=len(r)
  def descend(Q):
   y=np.clip(np.rint(Q/unit),low,high)
   x=unit*y;g=np.einsum('nij,nj->ni',H,x)-r
   for it in [range(Q.shape[1]),reversed(range(Q.shape[1]))]:
    for j in it:
     d=unit*np.clip(np.rint((x[:,j]-g[:,j]/H[:,j,j])/unit),low,high)-x[:,j]
     x[:,j]+=d;g+=H[:,j]*d[:,None]
   return x,quad(H,x)-2*np.einsum('ni,ni->n',r,x)
  x,z=descend(Q);v,c=descend(old)
  x[c<z]=v[c<z]
  return np.rint(x/unit).astype('i1'),x
 return best
def proto(M,n):
 _,_,_,_,_,_,alpha,bias,_=readold()
 b=Parts();X=np.concatenate([bias[b.wr],alpha[b.wr]],axis=-1)
 # Y selects a column only after the bin is available. Noncommitted writes have zero mass.
 W=np.stack([M[:,16:48,16:48],M[:,48:,48:]],axis=1).reshape(-1,32,32)
 a=collapse(W,(2*b.slot[:,None]+np.arange(2)).reshape(-1),768)
 rows=[]
 for k in (64,128,192,256,320):
  q=Parts();h,C,y,l=cond(X,a,k,pair_project(bias,alpha))
  assert np.array_equal(y,np.concatenate([bias[C],alpha[C]],1))
  q.T[:,24:]=C[h].reshape(384,32);assert not np.array_equal(q.T,b.T);label=f'W{k}'
  q.save(label);dump(work18/(label+'.map'),h.astype('u1'if k<=256 else '<u2').tobytes()+C.tobytes())
  stat=dict(label=label,keys=k,bytes=768*(1+int(k>256))+k*16,loss=l.sum(),peak=l.max(),used=len(set(h)))
  rows.append(stat);print(stat,flush=True);save18('writes',rows)
def inputs(V):
 q=Parts();rows=[];U=V[:1536]
 x=q.input().astype(float)
 for k,unit in [(256,8),(256,16),(192,8),(128,8),(384,8),(512,8),(768,8),(916,8)]:
  if k==916:
   h=q.ix&1023;C=(split4(q.terms).astype(float))
   C[h]=np.clip(np.rint(x/8),-127,127)
   y=C*8;l=quad(U,y[h]-x)
  else:h,C,y,l=cond(x,U,k,scalar_project(unit,-127,127))
  key=f'I{k}_{unit}';dump(work18/(key+'.map'),h.astype('u1'if k<=256 else '<u2').tobytes()+C.astype('i1').tobytes())
  stat=dict(label=key,keys=k,bytes=1536*(1+int(k>256))+16*k,loss=l.sum(),peak=l.max(),used=len(set(h)))
  rows.append(stat);print(stat,flush=True);save18('inputs',rows)
if __name__=='__main__':
 M,V,n=data()
 if 'W'in sys.argv:proto(M,n)
 if 'I'in sys.argv:inputs(V)
