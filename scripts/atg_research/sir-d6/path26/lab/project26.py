from dataset26 import *
eye=np.eye(16).ravel()
def stats(part='train'):
 with np.load(work26/(part+'.gram'))as z:return [z[k]for k in ('A','X','B','C')]
class Model:
 def __init__(self,tr,dev,layer,g=-1,controls=4):
  self.tr=tr;self.dev=dev;self.layer=layer
  n=tr[-1].sum(axis=0)
  self.ix=np.flatnonzero((n[:,0]>0)&((g<0)|(n[:,1]==(g+1)*n[:,0])))
  self.groups=np.arange(7)if g<0 else np.array([g])
  self.k=controls
  A,X,B,C=tr
  self.A=A[layer][:,self.groups].sum((0,1))/2
  self.X=X[layer].mean(0)[self.ix,:,:controls]
  self.B=B.mean(0)[self.ix,:controls,:controls]
  self.V=np.linalg.solve(self.B+np.eye(controls)*.0002,self.X.transpose(0,2,1))
  self.M=self.A-np.einsum('ijk,ikl->jl',self.X,self.V,optimize=True)
  self.R=self.M+np.eye(256)*1.e-7
 def score(self,W):
  d=eye-W.ravel();u=self.V@d
  results=[]
  for A,X,B,C in [self.tr,self.dev]:
   k=self.k
   for c in range(2):
    Q=A[self.layer,c,self.groups].sum(0)
    S=d@X[self.layer,c,self.ix];T=B[c,self.ix]
    raw=d@Q@d
    value=raw-np.sum(2*S[:,:k]*u)+np.sum((T[:,:k,:k]@u[:,:,None])[:,:,0]*u)
    delta=np.sum(T[:,:k,4]*u)-S[:,4].sum()
    results.append((raw*.5,value*.5,value*.5+delta))
  a,b,c,e=results
  return dict(fit=(a[1]+b[1])/2,LB=c[1],RA=e[1],mean=(c[1]+e[1])/2,rawLB=c[0],rawRA=e[0],costLB=c[2],costRA=e[2])
def bases(M):
 h=M.reshape(16,16,16,16)
 def root(T):
  a,b=np.linalg.eigh(T);return (b*np.sqrt(a))@b.T
 l=root(np.einsum('ijlj->il',h));r=root(np.einsum('ijik->jk',h))
 a,b,c=np.linalg.svd(l@r)
 return np.linalg.solve(l,a),np.linalg.solve(r,c.T)*b
def solve(M,n,steps=10):
 if n==0:return np.empty((16,0)),np.empty((16,0))
 a,b=bases(M)
 def fit(q,right):
  W=np.kron(np.eye(16),q) if right else np.kron(q,np.eye(16))
  # each column of W is vec of a single coordinate of the unknown factor
  Q=W.T@M;F=np.linalg.solve(Q@W,Q@eye)
  return F.reshape(16,n) if right else F.reshape(n,16).T
 u=a[:,:n];v=b[:,:n]
 for k in range(steps):
  u=np.linalg.qr(fit(v,True))[0];v=fit(u,False)
 return u,v
def remove(M,rotation=True):
 active=list(range(16));design={}
 while active:
  idx=np.concatenate([np.arange(16)+16*i for i in active])if rotation else np.array(active)*17
  Q=M[idx];p=np.linalg.solve(Q[:,idx],Q@eye);w=np.zeros(256);w[idx]=p
  design[len(active)]=w.reshape(16,16)
  # compute exact increase from deleting any active row via block inverse
  V=np.linalg.inv(Q[:,idx]);k=16 if rotation else 1
  cost=[]
  for j,i in enumerate(active):
   v=slice(j*k,(j+1)*k)
   cost.append(p[v]@np.linalg.solve(V[v,v],p[v]))
  active.pop(np.argmin(cost))
 return design
def main(write=True):
 tr=stats();dv=stats('select');rows=[];pool=[]
 for layer in range(3):
  for controls in [0,4]:
   m=Model(tr,dv,layer,controls=controls)
   candidates=[remove(m.R,z)for z in (False,True)]
   for n in (0,4,6,8,10,12,14,15,16):
    if n==16:w=np.eye(16)
    else:
     u,v=solve(m.R,n,16);w=u@v.T
    for method,proj in [('free',w)]+([('diag',candidates[0][n]),('axis',candidates[1][n])]if 0<n<16 else []):
     vals=m.score(proj)
     rows.append(dict(no=len(rows),layer=layer,controls=controls,n=n,method=method,norm=np.linalg.norm(proj),**vals))
     pool.append(proj)
    if write:print(layer,controls,n,*[round(t['mean'],5)for t in rows[-(3 if 0<n<16 else 1):]],flush=True)
 if write:
  save26('rank',rows)
  with (work26/'proj.f64').open('wb')as f:f.write(np.array(pool,'<f8').tobytes());f.flush();os.fsync(f.fileno())
 return rows,np.array(pool)
if __name__=='__main__':main()
