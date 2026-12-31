from price import *
from concurrent.futures import ProcessPoolExecutor
lib.sweep.argtypes=[ci,pp,pp,pp,ci,ci,cd,ci,pp,ci,pp,pp];lib.sweep.restype=None
ANGLES=[1,-1,2,-2,4,-4,8,-8,16,-16,32,-32]
planes=list(it.combinations(range(16),2))
P0=np.array([(i,j,t)for i,j in planes for t in ANGLES],'i4')
def sheet(i):
 d=dataset(i);tu=d['tu'];ac=d['ac'].astype('i4');inds=d['ids']
 t=tu[inds];fr,w,h,L,Q,I,sbt,mt,nt,sc,shift,n=t.T
 idx=np.full(len(tu),-1);idx[inds]=np.arange(len(inds))
 orig=np.repeat(np.arange(len(tu)),tu[:,-1]);b=idx[orig]
 j,ix,state,y,de,pe,sign=ac.T
 valid=(b>=0)&(j<20);sub=(b>=0)&(j<16);dest=(b[sub],j[sub])
 lev=np.zeros((len(t),20),'i4');lev[b[valid],j[valid]]=sign[valid]*((ix[valid]+1)//2)
 H=np.zeros((len(t),10));p=np.zeros((len(t),16,7))
 H[:,0]=w*h/1024/(.57*2**((Q+.25)/3));H[:,1]=np.ldexp(sc.astype(float),-shift)
 H[:,2]=L;H[:,4]=I;H[:,5]=w;H[:,6]=h;H[:,7]=fr;H[:,8]=n;H[:,9]=Q
 # Exact phase at j=15 by all higher parity contributions, state at indices >L is 0.
 hit=(b>=0)&(j>=16)
 for a in (0,1):
  hh=hit&(j%2==a)
  H[:,3]+=2**a*(np.bincount(b[hh],weights=(ix[hh]+1)//2,minlength=len(t)).astype('i8')%2)
 p[:,:,:3]=d['proj'].transpose(0,2,1)
 p[dest[0],dest[1],0]=(y[sub]+de[sub])*sign[sub]
 p[dest[0],dest[1],1]=(y[sub]+pe[sub])*sign[sub]
 p[:,:,4]=lev[:,:16];p[dest[0],dest[1],5]=y[sub]*sign[sub]
 v=H[:,3].astype('i4')
 for k in range(15,-1,-1):
  p[:,k,6]=v
  p[:,k,3]=ratekeys(None,np.full(len(t),k),L,I,np.sum(np.minimum(3,abs(lev[:,k+1:k+5])),1))
  v=(v//2^(abs(lev[:,k])%2))+2*(v&1)
 assert np.array_equal(p[dest[0],dest[1],6],state[sub])
 corner=np.load(data/f'corner{i}.npy')
 # Prediction corner reflection gives one sign for every frequency.
 y,x=np.array(scan4()).T
 orient=np.where(((corner[:,0:1]<0)*x+(corner[:,1:2]<0)*y)%2,-1,1).astype('i4')
 return H,p,orient
def sweep(h,p,o,pairs=P0,lookup=0,field=0,kind=0,rho=1.):
 n=len(h);v=np.empty((n,len(pairs)+1,2))
 assert p.shape==(n,16,7) and h.shape==(n,10) and o.shape==(n,16)
 assert all(x.flags.c_contiguous for x in (h,p,o,pairs,rate))
 lib.sweep(n,*ptr(h,p,rate),field,kind,rho,len(pairs),pairs.ctypes.data,lookup,*ptr(o,v))
 return v
def fit(i):
 h,p,o=sheet(i);b=int(points()[i-6]['whole_bits'])
 # rotation reversal is already evaluated in the pair table
 T=np.zeros((2,2,len(P0),6))
 for j in range(0,len(h),240):
  g=slice(j,j+240);z=sweep(h[g],p[g],o[g]);best=z[:,0:1,0];rr=z[:,0:1,1]-best
  gain=best-z[:,1:,0];gap=z[:,1:,1]-best
  free=(1-gap.clip(0,1))-(1-rr.clip(0,1))
  loose=(1-(gap+gain).clip(0,1))-(1-rr.clip(0,1))
  rel=1.*(gap<=1)-(rr<=1)
  agg=np.stack([gain,free,loose,rel,gain.clip(0),gain.clip(max=0)],-1)
  for group in [0,1]:
   ix=np.where(h[g,4]==group)[0]
   T[group,0]+=agg[ix].sum(0)
   if len(ix):
    st=o[g][ix];r=st[:,P0[:,0]]*st[:,P0[:,1]];idx=np.arange(len(P0))^(r<0)
    T[group,1]+=agg[ix[:,None],idx].sum(0)
 np.save(cache/f'rot{i}.npy',T*100/b)
 print(i,len(h),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(6)as ex:list(ex.map(fit,ids('learn','select')))
