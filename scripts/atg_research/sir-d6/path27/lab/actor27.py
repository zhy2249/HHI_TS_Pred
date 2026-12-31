from frame27 import *
import time
row=np.arange(384);lane=np.arange(16)
def snap(H,b,raw,readable):
 # Coupled discrete slope and intercept in a fixed channel. Larger than signed bounds is never emitted.
 W=H.copy();B=b.copy()
 x=expand(raw);eye=np.eye(5)
 if not readable:W[...,0,:]=0;W[...,:,0]=0;W[...,0,0]=1;B[...,0]=0
 force=np.array([1.,.05,.005,.05,.005])*1.e-16
 X=np.linalg.solve(W+eye*force,(B+force*x)[...,None])[...,0]
 C=np.zeros_like(raw,int)
 C[...,0]=np.rint(X[...,0]).clip(-7,7).astype(int)if readable else 0
 for j in (1,3):
  C[...,j+1]=np.rint(X[...,j+1]).clip(0,255).astype(int)
  C[...,j]=np.rint(X[...,j]*256/(256.-C[...,j+1])).clip(-127,127).astype(int)
 d=lambda a,f:np.sum((a@f[...,None])[...,0]*f,-1)-2*(f*B).sum(-1)
 best=d(W,expand(C));oldcost=d(W,x)
 C=np.where((best<oldcost)[...,None],C,raw)
 def reset(C):return expand(C)
 for it in range(3):
  X=reset(C)
  if readable:
   r=B[...,0]-(W[...,0,:]*X).sum(-1)
   C[...,0]=np.rint(X[...,0]+r/np.maximum(W[...,0,0],1.e-19)).clip(-7,7)
   X[...,0]=C[...,0]
  for j in (1,3):
   u,v=X[...,j],X[...,j+1]
   q=W[...,j,j];p=W[...,j,j+1];t=W[...,j+1,j+1]
   f=B[...,j]-(W[...,j,:]*X).sum(-1)+q*u+p*v
   g=B[...,j+1]-(W[...,j+1,:]*X).sum(-1)+p*u+t*v
   A=(f/q)
   v0=(g-p*A)/np.maximum(t-p*p/q,1.e-20)
   ids=np.arange(-3,4)
   z=np.stack([np.rint(v0),v],-1)[...,None]+ids
   z=z.reshape((*v.shape,14)).clip(0,255)
   unit=1-z/256
   B0=np.rint((f[...,None]-p[...,None]*z)/np.maximum(q[...,None]*unit,1.e-35)).clip(-127,127)
   U=B0*unit
   test=U*(q[...,None]*U+2*p[...,None]*z-2*f[...,None])+z*(t[...,None]*z-2*g[...,None])
   ind=test.argmin(-1)[...,None]
   pick=lambda z:np.take_along_axis(z,ind,-1)[...,0]
   C[...,j]=pick(B0);C[...,j+1]=pick(z)
   X[...,j]=pick(U);X[...,j+1]=C[...,j+1]
 test=d(W,expand(C))
 return np.where((test<oldcost)[...,None],C,raw)
def total(W,d):
 return np.sum((W@d[:,:,None])[:,:,0]*d,axis=1)
def train(readable,save=True):
 begin=time.monotonic();T=read('train')[0];U=read('select')[0]/25.
 A=T.copy()
 if not readable:A[:,:16,:]=0;A[:,:,:16]=0
 diag=A.diagonal(axis1=1,axis2=2)
 A+=np.eye(80)[None,:,:]*(.004*diag[:,None,:]+.0007*diag.mean(0)[None,None,:]+1e-20)
 raw=old()[1]
 active=raw.copy()
 if not readable:active[:,:,0]=0
 V=expand(active);Y=V.reshape(-1,5)
 base=to_matrix(V)
 HH=A.reshape(384,5,16,5,16).transpose(0,2,4,1,3)
 H=HH[:,lane,lane].copy();H2=H.reshape(-1,5,5)
 opt=(H2@Y[:,:,None])[:,:,0]
 def cost(C,B=opt):
  Z=expand(C).reshape(-1,5)
  return (H2.reshape(-1,25)@(Z[:,:,None]*Z[:,None,:]).reshape(-1,25).T)-2*B@Z.T
 def full(C,l,q):
  return C[l[:,None],q]
 def energy(C,l,q):
  x=full(C,l,q);return total(A,to_matrix(expand(x)-V))
 def improve(C,l,q,steps=2):
  x=full(C,l,q);z=to_matrix(expand(x)-V)
  candidates=expand(C[l])
  for it in range(steps):
   for j in (range(16)if not it%2 else range(15,-1,-1)):
    cols=np.arange(5)*16+j
    b=(A[:,cols,:]@z[:,:,None])[:,:,0]
    a=candidates-candidates[row,q[:,j]][:,None,:]
    c=np.sum((a@H[:,j]+2*b[:,None,:])*a,-1)
    k=c.argmin(1);z[:,cols]+=a[row,k];q[:,j]=k
  return q,total(A,z)
 def assign(C):
  mat=cost(C).reshape(384,16,len(C),16)
  best=mat.min(3).sum(1).argmin(1);labels=mat[row,:,best,:].argmin(-1)
  return best,labels
 def tracks(C,l,q):
  x=expand(full(C,l,q))
  z=to_matrix(x-V)
  off=to_channel((A@z[:,:,None])[:,:,0])
  return ((H@x[:,:,:,None])[:,:,:,0]-off).reshape(-1,5)
 def optimize(C,l,q,quadratic=False):
  labels=(l[:,None]*16+q).ravel()
  rhs=tracks(C,l,q)if quadratic else opt
  ns=len(C)*16
  W=np.zeros((ns,5,5));B=np.zeros((ns,5))
  np.add.at(W,labels,H2);np.add.at(B,labels,rhs)
  good=np.bincount(labels,minlength=ns)>0
  E=C.copy().reshape(ns,5);E[good]=snap(W[good],B[good],E[good],readable)
  return E.reshape(len(C),16,5)
 # Start with a weighted row, then introduce new distinct local codebooks at rows with the most overflow.
 peak=total(A,base).argmax()
 C=active[peak:peak+1].copy();l,q=assign(C)
 for _ in range(7):
  C=optimize(C,l,q);l,q=assign(C)
 q,err=improve(C,l,q)
 trace=[];results=[]
 for budget in [1,2,4,8,16,24,32,48,64]:
  while len(C)<budget:
   i=err.argmax()
   candidate=active[i:i+1].copy()
   a,b=assign(candidate)
   b,v=improve(candidate,a,b,1)
   use=v<err;C=np.concatenate([C,candidate],0);l[use]=len(C)-1;q[use]=b[use];err[use]=v[use]
  for it in range(5):
   alt=optimize(C,l,q,it%2==1)
   r,s=assign(alt)
   s,er=improve(alt,r,s)
   p,ep=improve(alt,l,q.copy())
   keep=ep<er;r[keep]=l[keep];s[keep]=p[keep];er[keep]=ep[keep]
   # update whole banks only when current owners improve
   gain=np.bincount(l,weights=err-ep,minlength=len(C))
   a=gain>0;use=a[l];C[a]=alt[a]
   q[use]=p[use];err[use]=ep[use]
   # Reassess assignments after replacing banks
   r,s=assign(C);s,er=improve(C,r,s)
   use=er<err;l[use]=r[use];q[use]=s[use];err[use]=er[use]
  X=full(C,l,q).copy()
  if not readable:X[:,:,0]=raw[:,:,0]
  Z=delta(X,raw)
  assert np.max(abs(total(A,Z)-err))<1.e-8
  peak=total(U,Z)
  rec=dict(read=int(readable),banks=budget,occupied=len(set(l)),train=total(T,Z).sum(),test=peak.sum(),worst=peak.max(),bytes=8*384+384*(budget-1).bit_length()//8+budget*(80 if readable else 64)+(0 if readable else 3072))
  trace.append(rec);results.append([C.copy(),l.copy(),q.copy(),X.copy()])
  print(readable,budget,*[round(rec[key],6)for key in ('train','test','worst')],round(time.monotonic()-begin,2),flush=True)
 if save:
  label='together'if readable else 'joint'
  save27(label,trace)
  with (work27/(label+'.npz')).open('wb')as f:
   np.savez(f,**{str(i)+'_'+str(j):w.astype('<i2')for i,ans in enumerate(results)for j,w in enumerate(ans)});f.flush();os.fsync(f.fileno())
 return trace,results
if __name__=='__main__':
 for p in sys.argv[1:]or ['0','1']:train(bool(int(p)))
