from reader import *
lib4=ct.CDLL(str(root/'lab/light.so'))
lib4.repair.argtypes=lib.minimize.argtypes+[vp];lib4.repair.restype=None
def dp4(a,x):
 n,h,w=x.shape;m=np.empty((n,16,h,w),'i4');y=np.empty_like(m);j=np.empty((n,16,4),'f8')
 d=F(step(a));wt=F(h*w/1024/lam(a));g,k,v,t=setup(a,w,h);f=I(x);best=I(np.zeros((n,4)))
 lib4.repair(n,h*w,*addr(f,d,wt,g,k,rate,t,v),1,1.,1,*addr(m,y,j,best))
 return m,y,j,best
def bridge4(s,t):
 a,X,r,q,z,e,f,p,pair,side=s;n,h,w=X.shape
 V,H=geometry(h,w,t);x=fwd(X,V,H)
 m,y,j,tag=dp4(a,x)
 alive=j[:,:,2]>0
 loc=np.arange(16)[None,:];ord0=loc//4==tag[:,np.arange(16)%4]
 assert np.all(alive[ord0])
 assert np.all((label(m.reshape(n*4,4,h,w),4).reshape(n,16)==loc//4)|(~alive))
 c=np.sum((x[:,None].astype(float)-y)**2,(2,3))*(w*h/1024)/lam(a)[:,None]
 assert np.allclose((j[:,:,0]-j[:,:,1])[alive],c[alive],atol=1e-6)
 g,k0,v,last0=setup(a,w,h);gr=np.repeat(g,16);ch=np.empty_like(j)
 lib.charge(n*16,w*h,*addr(m,gr,k0,v,rate,rate9,last0,ch))
 assert np.allclose(ch[:,:,0],j[:,:,1])and np.all((ch[:,:,2]==loc%4)|(~alive))
 dx=(inv(y,V,H)-r[:,None]).astype(float)
 dot=lambda r0:np.einsum('bijk,bjk->bi',dx,r0)/lam(a)[:,None]
 d=X-r;raw=np.einsum('bijk,bijk->bi',dx,dx)/lam(a)[:,None]-2*dot(d)
 l=j[:,:,2].astype(int);u=j[:,:,3];nr=np.count_nonzero(m,axis=(2,3))
 fee=j[:,:,1]+flags(a,u,l)[:,:,1]
 res=np.stack([raw+fee,2*dot(d-e),2*dot(d-f),ch[:,:,1]-j[:,:,1],l*0,fee,nr,u,l],axis=2)
 res[:,:,0]+=np.where(alive,0.,big)
 return res.astype('f4'),ord0
def zstore(i,b):
 # For the specified direction only; no label inferred from the target price.
 A=[];Y=[];Z=[];O=[]
 for a,tab,legal,d,old,new in files(i,b):
  A.append((a,d,tab[a[:,-1]]))
 for s,(a,d,sel)in zip(observations(i,b),A):
  n,h,w=s[1].shape;assert np.array_equal(a[:,:16],s[0])
  xx={};u={};base=[];fixed=[]
  for t in range(sel.shape[1]):
   xx[t]=np.empty((n,16,9),'f4');ok=np.empty((n,16),bool)
   for j in np.unique(sel[:,t]):
    ix=sel[:,t]==j
    ss=tuple(None if v is None else v[ix]for v in s)
    xx[t][ix],ok[ix]=bridge4(ss,int(j))
   base.append(ok)
  for j,m0 in ([(0,1),(5,2)]if b else [(3,1)]):
   u[j,m0],ok=bridge4(s,basis(b,h,w,j));fixed.append((j,m0,ok))
  old1=records(s[0],d,None,xx,u,b,range(len(base)),False)
  alt1=records(s[0],d,None,xx,u,b,range(len(base)),True)
  o=np.column_stack([np.ones((n,4),bool)]+base)
  alt=o.copy()
  for t,m0,ok in fixed:alt[:,4+t*16+m0:4+(t+1)*16:4]=ok[:,m0::4]
  Y.append(old1);Z.append(alt1);O.append((o,alt))
 # combine with same DCT fallback
 return np.concatenate([v[0]for v in A]),np.concatenate(Y),np.concatenate(Z),np.concatenate([v[0]for v in O]),np.concatenate([v[1]for v in O])
def plus(i):
 res=[]
 for b in (0,1):
  a,z,p,u,v=zstore(i,b)
  for nm in ['four','one']:
   base=z.copy();rp=p.copy()
   if nm=='four':
    base[:,:,0]+=(~u)*big;rp[:,:,0]+=(~v)*big
   wt={'old':base,'active':trim(base,rp,b,'active')}
   opt={}
   for name in ['A','B0','Cg','D0']:
    op,c,f=profiles[name];q=wt[op];w=award(q,b,c,f);opt[name]=pick0(q,w)
   for j,k in [('B0','A'),('D0','A'),('D0','Cg'),('Cg','A')]:
    stats=sum0(i,nm,a[:,0],delta(opt[k],opt[j]))
    res.append(dict(i=i,b=b,solver=nm,tag=j+'-'+k,**stats))
 return res
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:
  x=sum(ex.map(plus,ids()),[])
 write('splice_split',x)
 from score import combine
 z=combine(x,['solver','tag'],4);write('splice',z)
 y=average(z,'splice_mean',['solver','tag'],list(z[0])[4:])
 for u in y:
  if u['split']in ['L26','eval']:print(u['split'],u['solver'],u['tag'],np.round([u[j]for j in ['raw','local','post','alt','Is','Bs']],5))
