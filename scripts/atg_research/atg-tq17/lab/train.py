from decision import *
def database(ii,kind,sample=0):
 d={}
 for i in ii:
  for a,X,r,q,z,err,final,flag in chunks(i):
   n,h,w=X.shape
   if kind==0 and max(h,w)>16:continue
   cho=a[:,5]==kind
   if sample:cho &= ((a[:,13]*65537+7*i)%sample==0)
   if not cho.any():continue
   d.setdefault((h,w),[]).append((a[cho],X[cho],z[cho],np.full(sum(cho),pct(i,1)/len(ii))))
 return {k:tuple(np.concatenate(r)for r in zip(*v))for k,v in d.items()}
def polar(A):
 l,s,r=np.linalg.svd(A,full_matrices=False);return l@r
def sizes(kind):return [4,8,16]+([32]if kind else [])
def units(kind):return 6 if kind else 2
def init(d,kind,mode):
 pairs=[22,23,32,33,42,24]
 B={}
 # inter two shared kernels per length; intra six slots with one per vertical/horizontal coordinate
 for n in sizes(kind):
  tags=[7,8]if not kind else [v for p in pairs for v in divmod(p,10)]
  B[n]=np.stack([polar(M(n)[k]) for k in tags])
 if mode=='old':return B
 T={n:np.zeros((2,n,n))for n in sizes(kind)}
 for (h,w),(a,X,z,wt)in d.items():
  # Within-class two complementary boundary priors. Use real unquantized residual, not the dequantized signal.
  X=X.astype('f8');w0=wt/(lam(a)*h*w);sel=(a[:,7]>=5)
  for F,n in [(X,w),(X.transpose(0,2,1),h)]:
   E=(F*F).sum(1);xx=E@np.linspace(1.,-1.,n);norm=E.sum(1)
   Y=F.transpose(0,2,1)@F
   for k in (0,1):
    mask=w0*sel*(xx>0 if k==0 else xx<=0)
    mask/=np.maximum(1.,norm/(h*w*lam(a)))
    T[n][k]+=(Y*mask[:,None,None]).sum(0)
 for n in sizes(kind):
  for k in range(2):
   C=T[n][k]
   ev,vec=np.linalg.eigh(C)
   G=vec[:,::-1].T
   T[n][k]=G*np.where(G[:,0:1]<0,-1,1)
  if not kind:B[n]=T[n].copy()
  else:
   # derive bases from low/high boundary energy priors plus their flat and difference variants
   g,h=T[n];a=polar(g+h);j=np.eye(n)
   B[n]=np.stack([h,h,h,g,g,h,g,g,a,h,h,a])
 return B
def integer(B):
 return {n:np.rint(A*64*np.sqrt(n)).astype('i4')for n,A in B.items()}
def indices(t,b):return ((2*t,2*t+1) if b else (t//2,t%2))
def operands(h,w,B,t,b):
 v,k=indices(t,b);return B[h][v],B[w][k]
def put(k,B):
 np.savez_compressed(model/(k+'.npz'),**{f'm{n}':v for n,v in integer(B).items()})
def get(k):
 with np.load(model/(k+'.npz'))as f:return {int(z[1:]):f[z].astype('i4')for z in f}
def price(a,m,l,mts,t=0):
 tag=flags(a,m,l)[:,:,mts];I=a[:,5,None]
 if not mts:return tag
 ok=np.where(I==0,True,np.where(m>32,True,np.where(m>6,t<4,t==0)))
 tail=np.where((I==1)&(m<=6),0,np.where((I==1)&(m>32)&(t>=2),3,2))
 return np.where(ok,tag+tail,1.e20)
def rule(m,t,b):
 # old: 2 bit for 4-transform choices, single when |levels| sum <=6 for intra
 s=np.arange(4)[None,:]
 four=(m>6)&(m<=32)if b else np.ones_like(m,dtype=bool)
 six=(m>32)if b else np.zeros_like(four)
 if t>=4:return np.zeros_like(m)
 return np.where(four, np.where(((s&1)==(t&1)), -1.,1e20),0.)
def allocate(d,B,kind,implicit):
 b=integer(B);obs={};earning=0;uses=np.zeros((6,2))
 for (h,w),(a,X,z0,wt)in d.items():
  N=len(a);base=None;best=np.full(N,1.e90);win=np.full(N,-1);Y=z0.copy()
  for t in range(-1,6 if kind else 4):
   V=0 if t==-1 else operands(h,w,b,t,kind)
   fx,m,z,u,A=project(a,X,V)
   j=u[:,:,0]+price(a,u[:,:,3],u[:,:,2],int(t>=0),t)
   if t>=0 and implicit:j=j+rule(u[:,:,3],t,kind)
   c=j.argmin(1);idx=np.arange(N);f=j[idx,c]
   if t<0:base=f
   ok=f<best;best[ok]=f[ok];Y[ok]=z[idx[ok],c[ok]];win[ok]=t
  earning+=(base-best)@wt
  for t in range(6 if kind else 4):
   take=win==t
   if take.any():
    uses[t]+=np.array([take.sum(),sum(wt[take])])
    obs[h,w,t]=(X[take].astype('f8'),Y[take].astype('f8')*(np.sqrt(w*h)/32.),(wt/lam(a))[take])
 return obs,earning,uses
def update(B,obs,kind,shrink=.05):
 # Joint linearization, followed by projection to the orthogonal group. Same matrix may act on both axes.
 g={n:np.zeros_like(A) for n,A in B.items()}
 for (h,w,t),(X,Y,p) in obs.items():
  v,k=indices(t,kind);P,Q=operands(h,w,B,t,kind);yy=Y*p[:,None,None]
  g[h][v]+=((yy@Q)@X.transpose(0,2,1)).sum(0)
  g[w][k]+=((yy.transpose(0,2,1)@P)@X).sum(0)
 ans={}
 for n,A in B.items():
  u=g[n];alpha=np.trace(u@A.transpose(0,2,1),axis1=1,axis2=2)/n
  ans[n]=polar(u+(np.maximum(alpha*shrink,0)+np.maximum(1.e-10,alpha.max()*0.01))[:,None,None]*A)
 return ans
def fit(task):
 start,kind,impl,loops=task
 key=f'{start}{kind}{impl}'
 d=database(ids('learn'),kind);B=init(d,kind,start);log=[]
 for j in range(loops+1):
  put(f'{key}_{j}',B)
  obs,earn,t=allocate(d,B,kind,impl)
  print(key,j,round(earn,6),t[:,0].astype(int),flush=True)
  log.append(dict(name=key,step=j,score=earn,**{f'u{k}':int(v)for k,v in enumerate(t[:,0])}))
  if j<loops:B=update(B,obs,kind)
 return log
if __name__=='__main__':
 tasks=[('cold',0,0,5),('old',0,0,5),('cold',0,1,5),('old',0,1,5),('cold',1,0,5),('old',1,0,5)]
 with ProcessPoolExecutor(6)as ex:write('training',sum(ex.map(fit,tasks),[]))
