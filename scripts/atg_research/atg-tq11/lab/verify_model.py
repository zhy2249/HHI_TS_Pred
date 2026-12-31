# Independent fixed R4 evaluator. Does not import any of the selection or training modules.
from init import *
from concurrent.futures import ProcessPoolExecutor
from cells import parse,cache
def fixed(f,r,t,count):
 table=js(data/f'pnarrow{t}.json')[:count]
 v=np.zeros(len(r),'i4')
 for rule in table:
  j=np.zeros(len(r),'i4')
  for k,(field,b)in enumerate(rule['tests']):
   # only passed causal fields are addressable
   j+=np.minimum(63,np.maximum(0,f[field]))>b if k==6 else (np.minimum(63,np.maximum(0,f[field]))>b).astype('i4')*(1<<(6-k))
  v+=np.take(rule['d'],j).astype('i4')
 gain=np.floor((181*(1+2*r)*(1023-2*r)+4096)/8192.)
 return np.clip(r+np.floor((gain*v.clip(-32,32)+1024)/2048),0,511).astype(int)
def audit(i,version='R4'):
 sizes=[8,4,6,4] if version=='R4' else [12,6,8,6]
 d,q,rem,id0,opt,both,code=parse(i)
 E=np.load(data/f'E{i}.npz')
 n=q['node'];S=n[:,2]+n[:,3];B=n[:,38]+n[:,39];X=q['maxX'];Y=q['maxY']
 F=n[:,40]+n[:,41];P=q['prediction']
 g=dict(shape=(15+2*S-n[:,10:14].sum(1)).clip(0,31),fill=F,near=np.maximum(n[:,38],n[:,39]),B=B,
  qp=n[:,0]-64,PA=P,QT=q['qtdepth'],sx=X,sy=Y,co=q['mask']//2,uv=(q['mask']&6)>0,rel=15+B-S,
  slice=q['inter'],aspect=15+X-Y,Q=np.searchsorted([23,28,33,38],n[:,0]-64))
 # prefix order from what has been read, without the final X/Y group length as a feature
 ix=q['which'];r=q['r'].astype(int);y=q['axis']-1;t=q['t']
 nxt=np.where(y==1,X[ix],Y[ix]);cur=np.where(y==1,Y[ix],X[ix])
 start=np.cumsum(q['count'])-q['count']
 seen=np.where(y==1,np.minimum(q['gx'][ix],t+1),np.minimum(q['gy'][ix],t))
 gap=t+y-seen
 U=np.where(t+y==0,0,np.where(gap==0,1,np.where(seen==0,2,np.where(gap==1,3,4))))
 f={k:v[ix]for k,v in g.items()}
 f.update(u=U,v=6*y+np.minimum(t,5),other=seen,front=(14+2*(t+seen)-B[ix]).clip(0,31),
  vol=25+2*(t+seen)-X[ix]-Y[ix],remain=cur-t,h=n[ix,3],k=(nxt//2).clip(0,5),
  l=np.searchsorted([0,2,5,9],nxt-seen),C=q['c']-711-39*y-(q['c']>=1125)*414,
  fast=E['axes'][:,1],slow=E['axes'][:,2],prior=r//8,polar=abs(r-256)//4)
 f.update(alive=(t+y>0)&(seen==t+y),stage=t)
 first=fixed(f,r,'A',sizes[0])
 assert np.all(t==np.arange(len(ix))-start[ix]-y*(q['gx']+(q['gx']<X))[ix])
 # the actual historic row at each possible branch, no lookup by current truth
 N=d['n'].astype(int);pp=np.arange(len(N));seq=np.repeat(pp,N);o=np.cumsum(N)-N
 t=np.arange(len(seq))-o[seq]+(d['edge'][seq]!=0)
 y=d['y'].astype(int);x=d['x'].astype(int);m=d['mass'].astype(int);w=d['occupied'].astype(int)
 p=d['position'].astype(int);l=d['span'].astype(int);ss=d['state'].astype(int)
 at=np.where(d['edge']==2)[0][id0]
 previous=np.r_[0,d['m'][:-1]].astype(int);previous[d['edge']==2]=0
 cls=(d['ctx']>=445).astype(int)+(d['ctx']>=837)
 r=E['pr'].astype(int);v=np.zeros(len(r),'i4');coords=np.unique(t)
 src=E['state']
 for key,nt,cond in [('S',sizes[1],t==0),('M',sizes[2],t==1),('G',sizes[3],t>=2)]:
  pos=seq[cond];a=id0[pos];fc={k:fld[a]for k,fld in g.items()};dy=x+y-2
  pack=dict(s=ss,outerX=x==x[at],low=ss%2,nz=d['nz'],relX=(12+x[at]-x).clip(0,31),relY=(12+y[at]-y).clip(0,31),x0=x,y0=y,xy=x+y,
       outerY=y==y[at],over=l-p,weight=m-w,span=l,step=d['step'],local=m,tilt=m-2*w+8,
       g=cls,Y=previous.clip(0,4),previous=previous,p=np.searchsorted([1,2,4,8,16,32,64],p),
       C=np.where(ss%2==1,18*(1+ss//2),0)+np.minimum(5,(m+1)//2)+np.where(dy<2,12,np.where(dy<5,6,0)),
       f=np.searchsorted([0,1,2,4,9,15],dy),sigP=np.where(d['edge']==0,d['pr']//8,63))
  fc.update({k:h[pos]for k,h in pack.items()})
  fc.update(addr=E['cls'][cond]%44,fast=src[cond,1],slow=src[cond,2],prior=r[cond]//8)
  v[cond]=fixed(fc,r[cond],key,nt)
 z=np.r_[first,v]
 target=np.load(cache/f'{version}_{i}.npz')['rows']
 if np.any(z!=target):print('bad',i,sum(z!=target),np.where(z!=target)[0][:3],len(first),flush=True)
 assert np.array_equal(z,target)
 return dict(i=i,all=len(z),match=int(sum(z==target)),nTU=len(q['gx']),maxIndex=int(max(z)))
if __name__=='__main__':
 with ProcessPoolExecutor(4) as ex:write('confirmed',list(ex.map(audit,range(40))))
 with ProcessPoolExecutor(4) as ex:write('confirmed6',list(ex.map(audit,range(40),['R6']*40)))
