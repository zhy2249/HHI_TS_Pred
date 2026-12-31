from moments import *
from screening import clusters
def mix(ii,cols):
 rows=[]
 for i in ii:
  h,G,D=getm(i);w=100/len(ii)/bits(i)
  rows.append((h,G[:,cols][:,:,cols]*w,D[:,cols]*w,np.full(len(h),w),np.full(len(h),i)))
 return tuple(np.concatenate(x)for x in zip(*rows))
def cluster(h,k):
 if k<6:return clusters(h,k)
 p,w,d,cu,L,qp,I,bt,T,Z,K,B,t,r=h.T;N=w*d
 if k==6:return (N>=512)*2+I
 if k==7:return (N>=512)*4+2*I+(L<16)
 if k==8:return (N>=512)*4+2*I+(K*16>N)
def solve(g,h):
 return np.linalg.pinv(g,hermitian=True,rcond=1e-7)@h
def vec(g,u):return np.einsum('ijk,k->ij',g,u)
def score(g,h,u):return np.einsum('ij,j->i',2*h-vec(g,u),u)
def pair(g,h,w):
 A=g.sum(0);b=h.sum(0);mu=solve(A,b);base=score(g,h,mu).sum()
 r=h-vec(g,mu)
 vals,U=np.linalg.eigh(A)
 keep=vals>1.e-7*vals.max()
 if not keep.any():return mu,mu,mu,-1.,0.,0.,0.
 U/=np.sqrt(np.maximum(vals,1.e-9));U=U[:,keep]
 B=r@U;c=B.T@(B/w[:,None]);s,v=np.linalg.eigh(c)
 # maximum of positive distances in the centered class <= top generalized eigenvalue times mass.
 a=v[:,-min(3,len(s)):]
 for _ in range(15):
  a=B.T@np.where(B@a>0,1.,-1.)
  a/=np.maximum(1.e-16,np.linalg.norm(a,axis=0))
 y=abs(B@a).sum(0);k=y.argmax();u=U@a[:,k]*y[k]
 p=mu+u;q=mu-u
 sym=np.maximum(score(g,h,p),score(g,h,q)).sum()-base
 assert sym<=s[-1]*w.sum()+1e-6
 # Generalize by fitting asymmetric centers from the same assignments.
 for _ in range(8):
  sel=score(g,h,p)>score(g,h,q)
  if min(sel.sum(),(~sel).sum())<10:break
  p=solve(g[sel].sum(0),h[sel].sum(0));q=solve(g[~sel].sum(0),h[~sel].sum(0))
 t=np.maximum(score(g,h,p),score(g,h,q)).sum()-base
 assert t>=sym-1.e-6
 return mu,p,q,s[-1],base,sym,t
def splitall(cols,k,dsets,obs,detail=False):
 hh,G,D,w,_=dsets;c0=cluster(hh,k)
 mod={};stats=[]
 for c in np.unique(c0):
  t=c0==c
  if t.sum()<64:continue
  m,p,q,v,b,x,y=pair(G[t],D[t,:,obs],w[t])
  mod[int(c)]=(m,p,q)
  f=w[t].sum()
  stats.append(dict(group=k,stage=obs,cell=c,n=t.sum(),unit=f,ceiling=v*f,rank=v,single=b,dualSym=x,dual=y,inc=y-f,net=y+b-f))
 return stats,mod
def apply(dsets,k,mod,obs):
 hh,G,D,w,who=dsets;c0=cluster(hh,k);out1=[]
 for c,(m,p,q)in mod.items():
  h=c0==c
  if not h.any():continue
  g=G[h];r=D[h];wp=w[h];iu=who[h]
  o=score(g,r[:,:,obs],m);a=score(g,r[:,:,obs],p);b=score(g,r[:,:,obs],q)
  z=a>b;t=np.where(z,a,b)
  hold=np.where(z,score(g,r[:,:,2],p),score(g,r[:,:,2],q));ref=score(g,r[:,:,2],m)
  for i in np.unique(iu):
   u=iu==i;f=wp[u].sum()
   out1.append(dict(i=int(i),group=k,stage=obs,cell=c,n=u.sum(),fee=f,base=o[u].sum(),net=t[u].sum()-f,inc=(t[u]-o[u]).sum()-f,post=hold[u].sum()-f,postinc=(hold[u]-ref[u]).sum()-f))
 return out1
def tests(col):
 cols=list(range(14))if col==14 else [6,5,9,4]if col==4 else [6,9]if col==2 else [5]
 train=mix(ids('learn'),cols);dev=mix(ids('select'),cols)
 st=[];a=[];p=[]
 for k in [0,1,6,7,8,4]:
  for j in [1,2]:
   s,m=splitall(cols,k,train,j)
   t=apply(dev,k,m,j)
   st.extend([dict(cols=col,**x)for x in s]);a.extend([dict(cols=col,**x)for x in t])
   live=[x['cell']for x in s if x['inc']>0]
   v=[x for x in t if x['cell']in live]
   r=dict(cols=col,k=k,obs=j,best=sum(max(0.,x['inc'])for x in s),sym=sum(max(0.,x['dualSym']-x['unit'])for x in s),bound=sum(max(0.,x['ceiling']-x['unit'])for x in s),on=len(live),select=sum(x['inc']for x in v),post=sum(x['postinc']for x in v),fee=sum(x['fee']for x in v),net=sum(x['net']for x in v))
   p.append(r)
 return st,a,p
if __name__=='__main__':
 with ProcessPoolExecutor(2)as ex:r=list(ex.map(tests,[1,2,4,14]))
 for j,k in enumerate(['gram_cells','gram_dev','gram']):
  write(k,sum([t[j]for t in r],[]))
 for q in sum([t[2]for t in r],[]):
  if q['obs']==1:print(q['cols'],q['k'],np.round(list(q.values())[3:],5))
