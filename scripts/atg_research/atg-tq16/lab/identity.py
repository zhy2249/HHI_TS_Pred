from core import *
rom=np.load(data/'k.npz');ipm=rom['g_aucIpmToTrSet'].astype(int);TS=rom['g_aucTrSet'].astype(int);idv=rom['g_aiIdLut'].astype(int)
# Pair 10 * vertical type + horizontal type. unknown MIP transpose and actual predicted direction
@lru_cache(None)
def menus(w,h):
 w0=w.bit_length()-3;h0=h.bit_length()-3;shift=[0,6,10,12][abs(w0-h0)]
 result=[]
 for j in range(71):
  if j>=67:t=j%2==0;mode=35;wide=j>=69;orig=0
  else:
   orig=j;z=j
   if w>h and 2<=j<2+shift:z=66
   if h>w and j>66-shift:z=2
   wide=t=z>34;mode=68-z if t else z
  a=ipm[h0*4+w0 if t else w0*4+h0,mode];u=TS[a];v=u//5+1;x=u%5+1
  if wide:v,x=x,v
  if max(w,h)<=16:
   if abs(orig-18)<=idv[w0,h0]:v[3]=6
   if abs(orig-50)<=idv[w0,h0]:x[3]=6
  result.append(10*v+x)
 return np.array(result,dtype='i4')
def menu(w,h):return np.unique(menus(w,h),axis=0)
def oldpair(t,w,h):
 return (77+t//2*10+t%2) if max(h,w)<=16 else 22-t//2*10-t%2
def relink(s):
 H,x,r,q,z,e,f,flag=s;n,h,w=r.shape
 T=H[:,7]-5;I=H[:,5];last=H[:,3];nz=H[:,11];u=abs(q).sum((1,2));s0=(T>=0)
 assert (last[s0]>0).all()and (T[(I==0)]<4).all()and (T[I==1]<np.where(u>32,6,np.where(u>6,4,1))[I==1]).all()
 # exactly recover all the stored nonzero dequant outputs from signed levels
 a=scan(w,h);m=q.reshape(n,-1)[:,a];t=abs(m)
 assert np.array_equal(w*h-1-(m[:,::-1]!=0).argmax(1),last)
 assert np.array_equal((m!=0).sum(1),nz)
 prev=np.zeros_like(m)
 for j in [0,1]:
  y=m[:,j::2]&1;prev[:,j::2]=(y[:,::-1].cumsum(1)[:,::-1]-y)&1
 prev[:,1:]=prev[:,:-1].copy();prev[:,0]=(m[:,1::2].sum(1)&1)
 c=(t>0)*(2*t-prev);a0=step(H)[:,None]
 a1=np.floor(a0*c+.5);a2=np.floor(a0*(c+1)+.5)
 chk=(c>0)*np.floor(a1+(63//np.maximum(1,c))*(a2-a1)/1024)*np.sign(m)
 assert np.array_equal(chk,z.reshape(n,-1)[:,a])
 assert (np.sum(flag,(1,2))<=4).all()and np.all(flag[q==0]==0)
 possible=np.zeros((n,100),bool)
 def match(ix,tag):
  if not len(ix):return
  yy=inv(z[ix],M(h)[tag//10],M(w)[tag%10]);good=(yy==r[ix]).all((1,2));possible[ix[good],tag]=True
 match(np.where(T<0)[0],0)
 for j in range(4):match(np.where((I==0)&(T==j))[0],oldpair(j,w,h))
 mn=menu(w,h)
 for tag in np.unique(mn):match(np.where((I==1)&s0&np.any(mn[:,T]==tag,axis=0))[0],tag)
 fail=np.where(~possible.any(1))[0]
 if len(fail):
  print('fail',w,h,len(fail),H[fail[:2]],flush=True)
  for tag in [10*y+x for y in range(7) for x in range(7)]:match(fail,tag)
  print('fix',np.unique(possible[fail].argmax(1),return_counts=True),sum(~possible.any(1)),flush=True)
  raise ValueError('unavailable menu')
 return possible
def run(i):
 out1={};rows0=[];z0=i<23
 if z0:tt=np.load(data/f't{i}.npz')
 for s in chunks(i):
  H=s[0];T=H[:,7]-5;I=H[:,5];n,h,w=s[1].shape
  P0=relink(s);k=f'{h}_{w}'
  out1['m'+k]=np.packbits(P0,axis=1)
  pred=np.zeros(len(T),int)-1
  if z0:
   mip,di,ti,m=tt['b'+k][:,:4].T
   pred=np.where(mip,67,np.clip(m,0,66))
  new=menus(w,h)[pred.clip(0),T]
  for b in [0,1]:
   mask=I==b;t=mask&(T>=0)
   rows0.append(dict(i=i,h=h,w=w,intra=b,tu=mask.sum(),mts=t.sum(),nz=H[t,11].sum(),pixels=h*w*t.sum(),ambig=(P0.sum(1)[t]>1).sum(),read=(z0*t).sum(),confirm=(P0[np.arange(n),new]&t&z0).sum() if b else t.sum()*z0,eligible=(mask&(b or max(w,h)<=16)).sum(),DC=(mask&(H[:,3]==0)).sum(),interBig=(t&(max(h,w)>16)&(not b)).sum()))
 np.savez_compressed(cache/f'id{i}.npz',**out1)
 return rows0
def possible(ar,h,w):return np.unpackbits(ar['m%d_%d'%(h,w)],axis=1)[:,:100].astype(bool)
if __name__=='__main__':
 if 'small'in sys.argv:print(sum(x['mts']for x in run(6)));sys.exit()
 with ProcessPoolExecutor(4)as ex:out1=sum(ex.map(run,ids()),[])
 write('identity',out1)
 for i in [0,1]:print(i,{k:sum(x[k]for x in out1 if x['intra']==i)for k in list(out1[0])[4:]})
