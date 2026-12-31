from stats11 import *
import time
GR=49
ia,ib=np.tril_indices(D)
def src(part):
 for x in tab11('packets_'+part):
  i=x['i'];v=co[i];assert v['part']==part
  a=mapped(i)
  assert len(a)==int(x['count'])
  # preserve observation order within each picture and role
  order=np.argsort(a['task'].astype(int)+GR*a['frame'].astype(int),kind='stable')
  g=a['g'][order].astype('f8');C=a['C'][order];t=a['task'][order];frames=a['frame'][order];n=a['n'][order]
  start=np.r_[True,(t[1:]!=t[:-1])|(frames[1:]!=frames[:-1])]
  assert np.all(n[:-1][~start[1:]]==256)
  yield i,g,C,t,frames,start
def lagged(g,h,start,decay,bias=64):
 # Value at row i only uses lower-index packets from the same frame and task.
 prev=np.zeros_like(g);acc=np.zeros(D);den=0.
 for j in range(len(g)):
  if start[j]:acc.fill(0);den=0.
  else:prev[j]=acc/(den+bias)
  acc*=decay;acc+=g[j];den=decay*den+h[j]
 return prev
def full(C):
 q=np.zeros((D,D));q[ia,ib]=C;q[ib,ia]=C;return q
def fit():
 decays=[0.,.5,.875,.984375]
 A=np.zeros((2,GR,D,D));B=np.zeros((2,len(decays),GR,D,D));C=np.zeros_like(B);mass=np.zeros((2,GR));t0=time.time()
 for i,g,z,t,frames,start in src('train'):
  h=z[:,0].astype(float);fold=int(next(row.split()[1]for row in (root/'work/train.txt').read_text().splitlines()if row.split()[0]==i))%2
  X=[lagged(g,h,start,d)for d in decays]
  for k in np.unique(t):
   ix=t==k
   A[fold,k]+=full(np.sum(z[ix],axis=0,dtype='f8'))
   mass[fold,k]+=h[ix].sum()
   for j,x in enumerate(X):
    C[fold,j,k]+=g[ix].T@x[ix]
    B[fold,j,k]+=x[ix].T@(x[ix]*h[ix,None])
  print(i,round(time.time()-t0,1),flush=True)
 with (work11/'mom.npz').open('wb')as f:
  np.savez(f,A=A,B=B,C=C,m=mass,decays=decays);f.flush();os.fsync(f.fileno())
def invsqrt(z,eps):
 w,V=np.linalg.eigh(z)
 return (V/np.sqrt(np.maximum(w,0)+eps))@V.T
def fitmat(A,B,C,m,j,idx,k,subset,lam=.05):
 a=A[:,k].sum(0);b=B[:,j,k].sum(0);c=C[:,j,k].sum(0)
 x=idx[:,None];y=idx[None,:]
 p=a[x,y]/max(.01,m[:,k].sum());q=b[x,y];r=c[x,y]
 ws=invsqrt(p,lam);wt=invsqrt(q,lam*np.trace(q)/len(q)+.05)
 u,L,v=np.linalg.svd(ws@r@wt)
 left=ws@u;right=v@wt
 energy=np.zeros(len(L));shrink=np.ones(len(L))
 for f in range(2):
  energy+=np.einsum('ij,ij->i',left.T@C[f,j,k][x,y],right)**2
 if subset=='cv':
  z1=np.einsum('ij,ij->i',left.T@C[0,j,k][x,y],right)
  z2=np.einsum('ij,ij->i',left.T@C[1,j,k][x,y],right)
  shrink=np.maximum(0,4*z1*z2/(1.e-12+(z1+z2)**2))
 elif subset=='noise':
  shrink=np.maximum(0,1.-4*len(q)/(L**2+1e-9))
 elif subset=='trans':
  shrink=np.minimum(1.,np.maximum(0.,1.-len(q)/(L**2+1.e-9)))
 elif subset=='shared':
  shrink=1/(1.+len(q)/(1e-6+L**2))
 return left,L*shrink,right
def functions():
 inp=np.load(work11/'mom.npz');A,B,C,m,decays=[inp[k]for k in ['A','B','C','m','decays']]
 specs=[];params=[]
 for key,id0 in [('base',np.arange(8)),('hx',np.arange(8,24)),('out',np.arange(24,40)),('dual',np.arange(40,56)),('all',np.arange(56))]:
  for j,dec in enumerate(decays):
   for cut in (['none','noise','cv','trans','shared']if key=='all'and j==2 else ['trans']):
    models=[fitmat(A,B,C,m,j,id0,k,cut)for k in range(GR)]
    for rank in ([1,4,8,16,56]if key=='all'and j==2 else [4]):
     q=np.zeros((GR,D,D));sp=0
     for k,(u,s,v)in enumerate(models):q[k][id0[:,None],id0[None,:]]=(u[:,:rank]*s[:rank])@v[:rank];sp+=(s[:rank]**2).sum()
     specs.append(dict(k=len(specs),key=key,j=j,decay=dec,cut=cut,r=rank,signal=sp));params.append(q)
 return specs,np.array(params),decays
def assess():
 specs,params,decays=functions()
 summary=[];blocks=[];t0=time.time()
 # full packet matrices only for quadratic costing
 for i,g,C,t,frame,start in src('select'):
  z=co[i];h=C[:,0].astype('f8');used=np.flatnonzero(~start);factor=100/(int(z['bits'])*np.log(2.))
  active=np.unique(t[used]);out=np.zeros((len(specs),GR,2))
  for j,d in enumerate(decays):
   prev=lagged(g,h,start,d)
   for k in active:
    ix=used[t[used]==k];n=len(ix)
    v=prev[ix];a=g[ix]
    ids=[s['k']for s in specs if s['j']==j];nb=len(ids)
    y=(v@params[ids,k].transpose(0,2,1))
    out[ids,k,0]=np.einsum('mij,ij->m',y,a)
    cost=np.zeros(nb)
    for f in range(0,n,256):
     b=ix[f:f+256];pred=y[:,f:f+256,:].transpose(1,2,0).copy()
     Hess=np.empty((len(b),D,D),dtype='f8')
     Hess[:,ia,ib]=C[b];Hess[:,ib,ia]=C[b]
     cost+=np.einsum('ijk,ijk->k',pred,Hess@pred)
    out[ids,k,1]=cost
  for pos,s in enumerate(specs):
   n,w=out[pos].sum(0)*factor
   summary.append(dict(i=i,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],k=pos,num=n,den=w,gain=n-w/2))
   for k in active:
    n,w=out[pos,k]*factor
    blocks.append(dict(i=i,k=pos,t=k,num=n,den=w))
  print(i,round(time.time()-t0,1),flush=True)
 save11('rank_design',specs);save11('rank_points',summary);save11('rank_detail',blocks)
 agg=report(summary,['num','den','gain'],['k'])
 save11('rank_test',[dict(**specs[r['k']],**{j:y for j,y in r.items()if j!='k'})for r in agg])
 for c in ['LB','RA']:print(c,[(r['k'],round(r['gain'],5),round(r['num'],5),round(r['den'],5))for r in sorted([x for x in agg if x['cfg']==c],key=lambda x:-x['gain'])[:6]])
if __name__=='__main__':
 for v in sys.argv[1:]:dict(fit=fit,assess=assess)[v]()
