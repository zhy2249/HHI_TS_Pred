from round28 import *
def load_metric():
 q=np.fromfile(work28/'reach28.metric','<f8').reshape(384,-1)
 H=q[:,:576].reshape(-1,24,24);H+=np.tril(H,-1).transpose(0,2,1).copy()
 A=q[:,576:].reshape(384,2,16,3,3);A+=np.triu(A,1).swapaxes(-2,-1).copy()
 check=tab28('reach');truth={r['i']:r for r in tab28('latent_train')}
 assert len(check)==77 and all(t['n']==truth[t['i']]['n']and t['digest']==truth[t['i']]['digest']for t in check)
 w,v=unpack(work28/'power_4.nn')
 # Use all 16 paired updates but keep the model size proportional to the number of records.
 a=v.transpose(0,2,3,1)
 return H.copy(),A.copy(),w.copy(),a.copy()
def merge(W,m,budgets):
 active=np.ones(len(m),bool);key=np.arange(len(m));w=W+1.e-8;x=m.copy()
 cost=np.full((len(m),len(m)),np.inf)
 def refresh(i):
  z=(w[i]*w)/(w[i]+w)
  dist=np.sum(z*(x[i]-x)**2,axis=1);dist[~active]=np.inf
  cost[:i,i]=dist[:i];cost[i,i+1:]=dist[i+1:]
 for i in range(len(m)):refresh(i)
 out={}
 for n in range(len(m),min(budgets)-1,-1):
  if n in budgets:out[n]=(np.cumsum(active)[key]-1).astype(int)
  if n==min(budgets):break
  i,j=divmod(cost.argmin(),len(m));assert active[i]and active[j]
  key[key==j]=i;x[i]=(w[i]*x[i]+w[j]*x[j])/(w[i]+w[j]);w[i]+=w[j]
  cost[j,:]=cost[:,j]=np.inf;active[j]=False;refresh(i)
 return out
def project(H,A,w,a,id,common):
 k=id.max()+1
 def roll(q):
  h=np.zeros((k,*q.shape[1:]));np.add.at(h,id,q);return h
 # regularize before aggregation to avoid unobserved directions
 hd=H.diagonal(axis1=-1,axis2=-2);ad=A.diagonal(axis1=-1,axis2=-2)
 P=H+np.eye(24)*(.025*hd+.0005*hd.mean(0)+.001)[:,None,:]
 G=A+np.eye(3)*(.018*ad+.0004*ad.mean((0,1,2))+.0001)[...,None,:]
 R=roll(P);U=roll(G);X=roll((P@w[...,None]));Y=roll(G@a[...,None])
 x=np.linalg.solve(R,X)[...,0].clip(-1.35,1.35)
 if common:
  # a and k are shared by both outcomes; the sole late operation is b[y].
  F=np.zeros((2,3,4))
  for y in (0,1):
   F[y,0,0]=1;F[y,1,1+y]=1;F[y,2,3]=1
  M=np.einsum('yia,kyqij,yjb->kqab',F,U,F)
  B=np.einsum('yia,kyqin->kqan',F,Y)
  z=np.linalg.solve(M,B)[...,0];z[:,:,0]=z[:,:,0].clip(0,255/256)
  z[:,:,1:]=np.linalg.solve(M[:,:,1:,1:],B[:,:,1:]-M[:,:,1:,:1]*z[:,:,0,None,None])[...,0]
  c=np.einsum('yia,kqa->kyqi',F,z)
 else:
  c=np.linalg.solve(U,Y)[...,0];c[...,0]=c[...,0].clip(0,255/256)
  c[...,1:]=np.linalg.solve(U[...,1:,1:],Y[...,1:,:]-U[...,1:,:1]*c[...,0,None,None])[...,0]
 c[...,1]=c[...,1].clip(-4,3.96875);c[...,2]=c[...,2].clip(-1.9,1.9)
 v=x[id]-w;d=c[id]-a
 loss=(np.einsum('ai,aij,aj->',v,H,v)+np.einsum('...i,...ij,...j->...',d,A,d).sum())*.5/math.log(2)
 return x,c,float(loss)
def run(save=True):
 H,A,w,a=load_metric()
 M=np.hstack([w,a.reshape(384,-1)])
 D=np.hstack([H.diagonal(axis1=1,axis2=2),A.diagonal(axis1=-1,axis2=-2).reshape(384,-1)])
 levels=[384,256,192,160,144,128,112,96,80,64]
 tree=merge(D,M,levels);data={};rows=[]
 for n,l in tree.items():
  data[f'i{n}']=l.astype('<u2')
  for common in (False,True):
   x,c,r=project(H,A,w,a,l,common)
   q=np.hstack([x[:,:16],c.transpose(0,3,1,2).reshape(n,96),x[:,16:]])
   data[f'm{n}_{int(common)}']=q.astype('<f4')
   rows.append(dict(id=len(rows),K=n,tied=int(common),size=1362+n*(88 if common else 120),predicted=r))
   if save:print(n,common,round(r,2))
 if save:
  with (work28/'seed.npz').open('wb')as f:np.savez(f,**data);f.flush();os.fsync(f.fileno())
  save28('cluster',rows)
 return rows,data
if __name__=='__main__':run()
