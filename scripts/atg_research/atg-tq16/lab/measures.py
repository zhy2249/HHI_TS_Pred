from train import *
# raw, norm in coefficient space, old approximate local and post error projections, modeled rate, independent reprice, terminal correction, l1, L
def label(m,code):
 n,_,h,w=m.shape;y=abs(m.reshape(n,4,-1)[:,:,scan(w,h)])
 j=np.arange(h*w);x=np.array([1,2,0,0,3,1])[j%6]
 if code==1:a=(y&1)*x
 elif code==2:a=(y>0)*(1+j%3)
 elif code==3:a=((y&1)*x)^(((y>>1)&1)*(1+j%3))
 elif code==4:a=(y&1)*(1+j%3)
 else:a=(y&1)*(j%2+1)
 return np.bitwise_xor.reduce(a,axis=2)
def observations(i,intra):
 ar=np.load(cache/f'id{i}.npz')
 te=np.load(data/f't{i}.npz') if (data/f't{i}.npz').is_file() else None
 for a,X,r,q,z,e,f,p in chunks(i):
  n,h,w=X.shape
  mask=(a[:,5]==intra)
  if not intra and max(w,h)>16:continue
  if not mask.any():continue
  pair=possible(ar,h,w)[mask].argmax(1)
  j=te[f'b{h}_{w}'][mask]if te is not None else None
  yield tuple(b[mask]for b in (a,X,r,q,z,e,f,p))+(pair,j)
def obsfeat(s):
 a,X,r,q,z,e,f,p,pair,j=s;n,h,w=X.shape
 m=(a[:,7]>=5);g=tariff(a,q);u=np.abs(q).sum((1,2))
 assert (g[:,3]==a[:,3]).all()
 rflags=flags(a,u[:,None],a[:,3:4])[:,0][np.arange(n),m.astype(int)]
 ex=np.where(m,np.where(a[:,5]==0,2,np.where(u<=6,0,np.where((u>32)&(a[:,7]>=7),3,2))),0)
 return np.c_[a[:,[0,1,2,3,4,5,7,11,13]],pair,g[:,2],u,rflags+ex,g[:,0],g[:,1],np.full(n,-1) if j is None else j[:,3]]
def feature(s,t,rho=1,span=1,code=0):
 a,X,r,q,z,e,f,p,pair,j=s;n,h,w=X.shape
 x,m,v,tr,y=project(a,X,t,rho,span,code)
 scale=lam(a)[:,None]
 d=y-r[:,None]
 ss=lambda g:np.sum(g,(2,3),dtype='f8')
 nom=ss(d*(d-2*(X-r)[:,None]))/scale
 near=ss(d*(d-2*e[:,None]))/scale
 post=ss(d*(d-2*f[:,None]))/scale
 coeff=ss((x[:,None]-v).astype(float)**2)*(w*h/1024)/scale
 d0=ss((X-r)[:,None].astype(float)**2)/scale
 rate=tr[:,:,1];l=tr[:,:,2];mass=tr[:,:,3]
 alt=np.stack([tariff(a,m[:,k]) for k in range(4)],1)
 assert np.allclose(alt[:,:,0],rate)and np.array_equal(alt[:,:,3],l)
 if not code:assert (alt[:,:,2]==np.arange(4)).all()
 else:
  assert (l>0).all() and (label(m,code)==np.arange(4)).all()
 assert np.allclose(tr[:,:,0],coeff+rho*rate)
 delta=l*0
 if j is not None:
  ix=scan(w,h)[l.astype(int)];ii=np.arange(n)[:,None];le=setup(a,w,h)[3]
  delta=(j[ii,4+ix%w]+j[ii,4+w+ix//w])/32768-le[l.astype(int)]
 return np.stack([nom,coeff-d0,near,post,rate,alt[:,:,1],delta,mass,l],2)
def chargeflag(a,v,b,mode):
 u,l=v[:,:,7],v[:,:,8]
 if mode<0:return flags(a,u,l)[:,:,0]
 return price(a,u,l,1,mode)
# vector fields: raw J, local J, post J, coeff J, raw with alt rate, raw with historical last, rate, raw dist, extra index/flag, exit, slot
def vectors(v,tag,t,extra=0):
 d,proj,local,post,r,r9,last,m,l=v.transpose(2,0,1)
 tax=tag+extra
 z=tax+r
 return np.stack([d+z,local+z,post+z,proj+z,d+tax+r9,d+z+last,z,d,tax,d*0+np.arange(4),d*0+t],2)
def pick(v,col=0):
 n=len(v);x=v.reshape(n,-1,v.shape[-1]);return x[np.arange(n),x[:,:,col].argmin(1)]
def select(x,y,col=0):return np.where((y[:,col]<x[:,col])[:,None],y,x)
def assess(i,b,s):
 a,X,r,q,z,e,f,p,pair,j=s;n,h,w=X.shape
 meta=obsfeat(s)
 base=feature(s,0)
 d=pick(vectors(base,chargeflag(a,base,b,-1),-1))
 if b==0:
  bank=np.stack([feature(s,oldpair(t,w,h))for t in range(4)],1)
  group=np.stack([vectors(v,chargeflag(a,v,b,t),t) for t,v in enumerate(bank.transpose(1,0,2,3))],1)
  ref=select(d,pick(group))
  return meta,d,ref,ref,ref,group
 # exact range over the geometry menus consistent with each old winner
 choices=menu(w,h);T=a[:,7]-5;known=(T>=0)
 legal=~known[:,None]|(choices[:,T].T==pair[:,None])
 assert legal.any(1).all()
 score={};num=np.arange(n);best=d.copy();bad=d.copy();bad[:,0]=-1e30
 if j is not None:
  mip,di,ti,mode=j[:,:4].T
  raw=menus(w,h)[np.where(mip,67,mode.clip(0,66))]
  guess=np.argmax(legal*(1+(choices[None,:,:]==raw[:,None,:]).sum(2)),1)
 else:guess=np.argmax(legal,1)
 pool=np.zeros_like(d)
 for k,row in enumerate(choices):
  m=d.copy()
  for t,tag in enumerate(row):
   if tag not in score:score[tag]=feature(s,int(tag))
   v=score[tag];p0=pick(vectors(v,chargeflag(a,v,b,t),t))
   m=select(m,p0)
  good=legal[:,k]
  keep=good&(m[:,0]<best[:,0]);best[keep]=m[keep]
  keep=good&(m[:,0]>bad[:,0]);bad[keep]=m[keep]
  pool[guess==k]=m[guess==k]
 assert (pool[:,0]>=best[:,0]-1.e-9).all()and(pool[:,0]<=bad[:,0]+1.e-9).all()
 meta=np.c_[meta,legal.sum(1),guess]
 return meta,d,best,bad,pool
def oldcase(i):
 for b in (0,1):
  arr=[assess(i,b,s)for s in observations(i,b)]
  z=list(map(np.concatenate,zip(*arr)));np.savez(cache/f'old_{i}_{b}.npz',**dict(zip(['meta','d','best','bad','guess','bank'],z)))
 print('old',i,flush=True)
def baseline(i,b):return dict(np.load(cache/f'old_{i}_{b}.npz'))
def summary(ii):
 z=[]
 for i in ii:
  for b in (0,1):
   r=baseline(i,b);m=r['meta'];d=r['d'];best,bad=r['best'],r['bad']
   pc=lambda x:pct(i,x.sum());x=(m[:,6]>=5);c=best[:,-1]>=0
   z.append(dict(i=i,I=b,N=len(d),mts=x.sum(),known=int((m[:,16]==1).sum()) if b else len(d),reselected=c.sum(),agree=(x==c).mean(),noMTS=pc(m[:,12]),noMTSbest=pc(d[:,0]-best[:,0]),noMTSmin=pc(d[:,0]-bad[:,0]),proxy=pc(d[:,0]-r['guess'][:,0]),withFee=pc(d[:,0]-d[:,8]-best[:,0]),withFeemin=pc(d[:,0]-d[:,8]-bad[:,0]),A=pc(m[:,12]+m[:,13]-best[:,0])))
 return z
if __name__=='__main__':
 L=ids('learn')+ids('select') if 'all' not in sys.argv else ids('eval')
 if 'smoke'in sys.argv:L=[6]
 with ProcessPoolExecutor(6)as ex:list(ex.map(oldcase,L))
 z=summary(L)
 for b in [0,1]:
  print(b,{k:round(np.mean([x[k]for x in z if x['I']==b]),4)for k in list(z[0])[2:]})
