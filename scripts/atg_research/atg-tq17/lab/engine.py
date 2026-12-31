from measures import *
from census import frameinfo
lib2=ct.CDLL(str(root/'lab/bridge.so'))
lib2.bridge.argtypes=lib.coset.argtypes;lib2.bridge.restype=None
# Columns: raw J without explicit index, near difference, post difference, alternate price difference, last adjustment, rate, K, sum, L
def dp(a,x,code):
 n,h,w=x.shape;m=np.empty((n,16,h,w),'i4');y=np.empty_like(m);j=np.empty((n,16,4),'f8')
 d=F(step(a));wt=F(h*w/1024/lam(a));g,k,v,t=setup(a,w,h);f=I(x)
 lib2.bridge(n,h*w,*addr(f,d,wt,g,k,rate,t,v),1,1.,1,*addr(m,y,j),code)
 return m,y,j
def costs(s,tag,code):
 a,X,r,q,z,e,f,p,pair,t=s;n,h,w=X.shape
 V,H=geometry(h,w,tag);x=fwd(X,V,H)
 if code:m,y,j=dp(a,x,code)
 else:m,y,j=solve(a,x,int(tag!=0))
 angle=inv(y,V,H);diff=(angle-r[:,None]).astype('f8')
 scalar=lambda x:np.einsum('bijk,bjk->bi',diff,x)/lam(a)[:,None]
 cost0=np.einsum('bijk,bijk->bi',diff,diff)/lam(a)[:,None]
 d=X-r;raw=cost0-2*scalar(d);loc=2*scalar(d-e);post=2*scalar(d-f)
 pos=j[:,:,2].astype('i4');u=j[:,:,3];kt=np.count_nonzero(m,axis=(2,3));suf=j[:,:,1]
 assert (pos>=int(tag!=0)).all()
 # Evaluate second frozen price on the word itself
 idx,pr,s0,last0=setup(a,w,h);g=np.repeat(idx,m.shape[1]);ch=np.empty_like(j)
 lib.charge(n*m.shape[1],w*h,*addr(m,g,pr,s0,rate,rate9,last0,ch))
 assert np.allclose(ch[:,:,0],suf) and np.all(ch[:,:,3]==pos)
 if code:
  assert np.all(ch[:,:,2]==np.arange(16)%4)
  assert np.all(label(m.reshape(n*4,4,h,w),code).reshape(n,16)==np.arange(16)//4)
 else:assert np.all(ch[:,:,2]==np.arange(4))
 delta=raw*0
 if t is not None:
  zz=s0[pos];ii=np.arange(n)[:,None]
  delta=(t[ii,4+zz%w]+t[ii,4+w+zz//w])/32768-last0[pos]
 fee=suf+flags(a,u,pos)[:,:,int(tag!=0)]
 return np.stack([raw+fee,loc,post,ch[:,:,1]-suf,delta,fee,kt,u,pos],2).astype('f4')
def basis(b,h,w,t):
 n='cold10_5'if b else 'graph0_3'
 B=get(n);return operands(h,w,B,t,b)
def menus0(s,b):
 a,X,r,q,z,e,f,p,pair,t=s;n,h,w=X.shape
 table=menu(w,h)if b else np.array([[oldpair(t,w,h)for t in range(4)]])
 mode=a[:,7]-5
 legal=~(mode[:,None]>=0)|(table[:,mode.clip(min=0)].T==pair[:,None])
 if t is not None and b:
  mip,di,ti,ang=t[:,:4].T
  g=menus(w,h)[np.where(mip,67,ang.clip(0,66))]
  selected=np.argmax(legal*(1+(table[None,:,:]==g[:,None,:]).sum(2)),1)
 else:selected=legal.argmax(1)
 assert legal.any(1).all()
 return table,legal,selected
def generate(task):
 i,b,code=task;out0={}
 for s in observations(i,b):
  a,X,r,q,z,e,f,p,pair,t=s;n,h,w=X.shape;k=f'{h}_{w}_';table,legal,selected=menus0(s,b)
  old=costs(s,0,0);out0[k+'d']=old
  out0[k+'a']=np.c_[a,pair,selected]
  out0[k+'l']=legal;out0[k+'t']=table
  for j in np.unique(table):
   res=[]
   for off in range(0,n,512):
    ss=tuple(None if u is None else u[off:off+512] for u in s)
    res.append(costs(ss,int(j),code))
   out0[k+str(j)]=np.concatenate(res)
  for name in ([0,5]if b else [3]):
   u=basis(b,h,w,name);out0[k+'R'+str(name)]=costs(s,u,code)
 np.savez(cache/f'y_{i}_{b}_{code}.npz',**out0)
 return i,b,code,sum(a.nbytes for a in out0.values())
def files(i,b,code=4):
 with np.load(cache/f'y_{i}_{b}_{code}.npz')as z:
  for key in z.files:
   if not key.endswith('_a'):continue
   k=key[:-1];a=z[key];l=z[k+'l'];table=z[k+'t'];d=z[k+'d']
   old={t:z[k+str(t)]for t in np.unique(table)}
   new={(0,1):z[k+'R0'],(5,2):z[k+'R5']} if b else {(3,1):z[k+'R3']}
   yield a,table,l,d,old,new
if __name__=='__main__':
 order=ids('eval') if 'test'in sys.argv else ids('learn')+ids('select')
 if 'smoke'in sys.argv:order=[7]
 with ProcessPoolExecutor(6)as ex:
  for t in ex.map(generate,[(i,b,4)for i in order for b in (0,1)]):print(t,flush=True)
