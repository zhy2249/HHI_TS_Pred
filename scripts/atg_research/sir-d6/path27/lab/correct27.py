import math
from actor27 import *
from trial27 import output
def adjoint():
 ref={v['i']:v for v in tab27('train_mark')};rec=tab27('adjoint')
 assert len(rec)==77 and all(all(ref[q['i']][s]==q[s]for s in ('active','writes','digest'))for q in rec)
 x=np.fromfile(work27/'true.f64','<f8')
 assert x.size==123076
 g=x[:61440].reshape(2,384,80);p=x[61440:-196].reshape(2,384,80)
 stat=x[-196:].reshape(2,49,2);assert np.allclose(stat[0,:,0],stat[0,:,1],rtol=1e-13,atol=0)
 return g,p*.5*math.log(2),stat
def objective(mode=1,reg=.16):
 G,F,S=adjoint()
 W=read()[0];d=W.diagonal(axis1=1,axis2=2).copy()
 target=d*.5+F[mode]*.5
 # guard against unseen rows and near-null directions. Relative cost measured in the same coordinates.
 guard=np.maximum(reg*target+.012*target.mean(0),1.e-18)
 return W+np.eye(80)[None,:,:]*guard[:,None,:],G[mode]
def continuous(H,B,base,alpha):
 z=np.linalg.solve(H,B[:,:,None])[:,:,0]*.5
 # avoid extreme moves in weakly identified directions
 lim=np.repeat([2.,10.,24.,10.,24.],16)
 v=np.maximum(abs(z)/lim,0.).max(1)
 z*=np.minimum(1.,1./np.maximum(1.e-12,v))[:,None]
 return to_matrix(expand(base))+z*alpha
def step(H,V,initial,side='all',steps=4):
 raw=initial.copy();Y=expand(raw)
 for j in range(steps):
  for i in range(16):
   idx=i+np.arange(5)*16
   K=H[:,idx[:,None],idx[None,:]]
   rhs=(H[:,idx,:]@(V-to_matrix(Y))[:,:,None])[:,:,0]+(K@Y[:,i,:,None])[:,:,0]
   a=snap(K,rhs,raw[:,i],True)
   if side=='read':
    g=rhs[:,0]-(K[:,0,1:]*Y[:,i,1:]).sum(1)
    a=raw[:,i].copy();a[:,0]=np.rint(g/K[:,0,0]).clip(-7,7)
   if side=='write':
    J=K.copy();r=rhs.copy()
    r[:,1:]-=K[:,1:,0]*Y[:,i,0,None];J[:,:,0]=0;J[:,0,:]=0
    a=snap(J,r,raw[:,i].copy(),False);a[:,0]=raw[:,i,0]
   raw[:,i]=a;Y[:,i]=expand(a)
 return raw
def gen(save=True):
 x=old()[1];a=[];b=[];stats=[]
 for m,side,alpha in [(1,'all',0.)]+[(m,z,p)for m in (0,1)for z in ('all','read','write')for p in (.25,.5,1.)]+[(1,'all',p)for p in (.125,.375,.75)]:
  H,B=objective(m)
  V=continuous(H,B,x,alpha)
  y=x.copy()if not alpha else step(H,V,x,side)
  z=delta(y,x)
  t=dict(model=len(a),method='shadow'+str(m),K=0,bytes=0,desc=side+'-'+str(alpha))
  d0=(B*z).sum();d1=total(H,z).sum()
  stats.append(dict(**t,count=(y!=x).sum(),linear=d0,price=d1,net=d0-d1))
  a.append(t);b.append(y)
  if save:print(*t.values(),round(d0-d1,6),int((y!=x).sum()),flush=True)
 if save:output('correct',a,b);save27('shadow',stats)
 return a,b,stats
if __name__=='__main__':gen()
