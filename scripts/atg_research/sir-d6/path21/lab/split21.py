from spectrum21 import *
I=np.eye(D)
sense=[list(range(37)),list(range(49,49+2*37))]
def conditional(R,g,base):
 # Profile nuisance coordinates out of the score and information matrix.
 idx=vars21(base)
 A=R[:,idx][:,:,idx];core=R[:,idx,8:]
 v=np.linalg.solve(A,g[:,idx,None])[:,:,0]
 grad=g[:,8:]-np.einsum('nij,ni->nj',core,v)
 Q=R[:,8:,8:]-core.transpose(0,2,1)@np.linalg.solve(A,core)
 return grad,Q
def signed(R,g,key,k,idx):
 r=g[idx,:k];H=R[idx,:k,:k];axis=np.eye(k);q=len(idx)
 def value(S):
  S=S.astype(float)
  energy=(H.reshape(q,k*k)@np.einsum('ni,nj->nij',S,S).reshape(len(S),-1).T)
  return ((r@S.T)**2/np.maximum(energy,1.e-20)).sum(0)
 # deterministic starts from individual best directions and their weighted combinations
 warm=np.linalg.solve(H,r[:,:,None])[:,:,0]
 seed=np.vstack([warm,np.ones(k),r,r.sum(0)])
 if q>1:
  h=H.sum(0);L=np.linalg.cholesky(h)
  y=np.linalg.solve(L,r.T)
  c=np.linalg.eigh(y@y.T)[1][:,-min(3,k):]
  seed=np.concatenate([seed,np.linalg.solve(L.T,c).T])
 z=np.where(seed<0,-1.,1.)
 z=np.unique(z*z[:,0,None],axis=0)
 def walk(S):
  start=value(S)
  for it in range(k+1):
   best=start.copy();where=-np.ones(len(S),int)
   w=np.repeat(S[:,None,:],k,axis=1)
   w[:,np.arange(k),np.arange(k)]*=-1
   alt=value(w.reshape(-1,k)).reshape(-1,k)
   which=alt.argmax(1);gain=alt[np.arange(len(S)),which]
   use=gain>start+1e-8
   if not np.any(use):break
   S[use,which[use]]*=-1;start[use]=gain[use]
  j=start.argmax();return S[j]*S[j,0],float(start[j])
 return walk(z)
def partition(train,key,who,swap=False,ridge=.1,lam=64.):
 n,g,H,_=train;_,R=objective(n,g,H,ridge,lam)
 T=g.copy()
 if swap:T[49:]+=H[49:,:,4]
 v,h=conditional(R,T,key)
 sign=np.zeros((20,30))
 for k,role in enumerate(logical()):
  count=int(K[k])
  if not count:continue
  ids=sum([pieces(count,role,j)for j in who],[])
  if not ids:continue
  part,_val=signed(h,v,key,count,ids);sign[k,:count]=part
 return sign
def project(train,key,who,split=None,swap=False,ridge=.1,lam=64.):
 n,g,H,_=train;_,R=objective(n,g,H,ridge,lam)
 w=np.zeros_like(g);basis=I[vars21(key)]
 for t in range(37):
  size=int(K[G[t]]);X=basis
  if split is not None and size:
   X=np.vstack([X,I[8:8+size]if isinstance(split,str) else np.r_[np.zeros(8),split[G[t]]/2]])
  for side in who:
   for u in pieces(size,[t],side):
    w[u]=solve(X,R[u],g[u]+(H[u,:,4]if swap and side else 0))
    if swap and side:w[u,4]-=1
 return w
def test():
 tr=meter('train');dev=meter('select')
 out=[]
 for key in ('z','u','p'):
  for focus in ('none','read','write','both','full'):
   split=None if focus=='none'else'full'if focus=='full'else partition(tr,key,dict(read=[0],write=[1],both=[0,1])[focus])
   w=project(tr,key,[0,1],split)
   for label,a in [('train',tr),('select',dev)]:
    sg=score(w,a[1],a[2])*a[3]
    out.append(dict(base=key,mask=focus,part=label,read=sum(sg[sense[0]]),write=sum(sg[sense[1]]),joint=sum(sg)))
    if label=='select':print(key,focus,*[round(out[-1][n],5)for n in ('read','write','joint')])
 save21('split',out)
if __name__=='__main__':test()
