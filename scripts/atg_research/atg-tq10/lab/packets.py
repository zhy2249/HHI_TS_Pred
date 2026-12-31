from core import *
from concurrent.futures import ProcessPoolExecutor
cache=F/'cache';cache.mkdir(exist_ok=True)
rate=np.load(data/'rate.npy').reshape(4,80,16)
assert rate.shape==(4,80,16) and np.array_equal(rate[0],rate[2])
def pack(i):
 d=dataset(i);r=points()[i-6];tu=d['tu'];ac=d['ac'].astype('i4')
 fr,w,h,l,Q,I,sbt,mt,nt,sc,sh,n=tu.T
 start=np.cumsum(l+1)-l-1;u=np.repeat(np.arange(len(l),dtype='i4'),l+1);jj=np.arange(len(u))-start[u]
 j,ix,state,y,de,pe,sign=ac.T;bel=np.repeat(np.arange(len(n),dtype='i4'),n);idx=start[bel]+j
 M=np.zeros(len(u),dtype='i4');M[idx]=(ix+state%2)//2
 assert np.all(M[start+l]>0)
 D=np.ldexp(sc.astype(float),-sh)
 c=np.floor(ix*D[bel]+.5);cp=np.floor((ix+1)*D[bel]+.5)
 assert np.all(y==np.floor(c+(63//ix)*(cp-c)/1024))
 x=np.zeros(len(u),float);x[idx]=(y+de)*sign
 p=np.zeros_like(x);p[idx]=(y+pe)*sign
 old=np.zeros(len(u),'i4');old[idx]=y*sign
 nu=np.arange(len(u));m1=np.cumsum(M%2*(jj%2==0));m2=np.cumsum(M%2*(jj%2==1));a=(m1[start+l][u]-m1)%2;b=(m2[start+l][u]-m2)%2
 s=np.where(jj%2,b*2+a,a*2+b)
 assert np.array_equal(s[idx],state)
 assert np.all(s[start+l]==0)
 yl=np.r_[0,np.cumsum(M.clip(max=3))];act=yl[nu+1+np.minimum(4,l[u]-jj)]-yl[nu+1]
 key=ratekeys(M,jj,l[u],I[u],act)
 assert key.max()<80
 slope=w.astype(float)*h/1024/(.57*2**((Q+.25)/3))
 info=[];gt=[];f=np.cumsum(n)
 for mode in ('fixed','occupied'):
  L0=d['ids'] if mode=='fixed' else np.arange(len(l))
  L=L0[(l[L0]>=3)if mode=='fixed'else(n[L0]>=4)]
  size=np.where((l[L]>=5)if mode=='fixed'else(n[L]>=6),6,4)
  ranking=np.minimum(np.arange(6),size[:,None]-1)
  pos=start[L,None]+ranking if mode=='fixed'else idx[f[L,None]-ranking-1]
  J=jj[pos];nextpos=np.concatenate([start[L,None],pos[:,:5]+1],axis=1)
  gap=pos-nextpos;assert np.all(gap[np.arange(6)<size[:,None]]>=0)
  gap=np.maximum(gap,0)
  tok=np.zeros((len(L),6,4))
  if mode=='occupied':
   for st in range(4):
    z=st//2+2*(st%2)
    for odd in [0,1]:
     vs=np.where((jj+odd)%2==1,st,z);zfee=np.r_[0.,np.cumsum(rate[vs,key,0])]
     tok[:,:,st]+=np.where(J%2==odd,zfee[pos]-zfee[nextpos],0)
  packet=np.zeros((len(L),6,14))
  if mode=='fixed':
   t=d['proj'][np.where(l[L0]>=3)[0]]
   # exact archived sign-aligned projections on occupied slots, DCT on otherwise missing zeros
   x0=np.where(M[pos]>0,x[pos],t[:,0,:6]);p0=np.where(M[pos]>0,p[pos],t[:,1,:6])
   raw=t[:,2,:6]
  else:x0=x[pos];p0=p[pos];raw=np.zeros_like(x0)
  packet[:,:,:10]=np.stack([x0,p0,raw,M[pos],s[pos],key[pos],gap,old[pos],J,J==l[L,None]],2)
  packet[:,:,10:]=tok
  head=np.stack([D[L],slope[L],size,s[pos[np.arange(len(L)),size-1]],I[L],w[L],h[L],fr[L],l[L],Q[L],n[L],mt[L],nt[L],L],1)
  assert np.all(np.abs(x0)/D[L,None]<6000)
  for t in range(5,0,-1):
   oldst=s[pos[:,t]]; qst=(oldst//2^M[pos[:,t]]%2)+2*(oldst%2)
   nextst=np.where(gap[:,t]%2,qst//2+2*(qst%2),qst)
   assert ((nextst==s[pos[:,t-1]])|(size<=t)).all()
  np.savez(cache/f'{mode}{i}.npz',p=packet,h=head)
  info.append(dict(i=i,mode=mode,title=r['title'],qp=r['qp'],cfg=r['cfg'],start=r['start'],frames=r['frames'],role=r['role'],bits=r['whole_bits'],tu=len(tu),examined=len(L0),used=len(L),six=int(sum(size==6)),first=int(sum(fr[L]==0)),intra=int(sum(I[L]==1)),slots=int(size.sum())))
 return info
def get(i,mode='fixed'):
 with np.load(cache/f'{mode}{i}.npz')as f:return f['p'],f['h']
if __name__=='__main__':
 with ProcessPoolExecutor(3)as f:r=sum(f.map(pack,range(6,32)),[])
 save('coverage',r)
 for m in ['fixed','occupied']:print(m,sum(t['used']for t in r if t['mode']==m))
