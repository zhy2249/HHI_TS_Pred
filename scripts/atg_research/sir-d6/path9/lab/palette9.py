from matrix9 import *
import math
def feature(a,w):
 a=np.asarray(a)/256.;b=(1-a)*np.asarray(w)/32.
 return np.stack([b*b,2*a*b,a*a,-2*b,-2*a,np.ones_like(b)],axis=-1)
ag=np.repeat(levels,255)
ug=np.tile(np.arange(-127,128),len(levels))
arr=feature(ag,ug)
def loss(h,prior=.0005,gain=0.):
 a,w=param9();a=a/256.;b=(1-a)*w/32.
 x,y,z,t,u=h.T
 # Keep well-defined defaults at unvisited coordinates.
 ridge=x.sum()/N*prior
 x=x+ridge;z=z+ridge
 t=t*gain;u=u*gain
 return np.column_stack((x,y,z,x*b+y*a+t,y*b+z*a+u,x*b*b+2*y*b*a+z*a*a+2*t*b+2*u*a))
def allocate(points,k,passes):
 # Start with a sequence of nested splits. Update each centroid on the original finite gate/bias grid.
 ids=np.zeros(N,dtype=int);chosen=[]
 def improve(count):
  nonlocal chosen
  stat=np.stack([np.bincount(ids,weights=v,minlength=count)for v in points.T],axis=1)
  p=stat@arr.T
  chosen=np.argmin(p,axis=1).tolist()
  unused=[i for i in range(count)if stat[i,0]==0]
  if unused:
   rank=np.argsort(-errors)
   for i in unused:
    j=next(j for j in rank if loc[j] not in chosen)
    chosen[i]=loc[j]
 def assign():
  ids=np.zeros(N,dtype=int);error=np.zeros(N)
  for j in range(0,N,2400):
   scores=points[j:j+2400]@arr[chosen].T
   k=np.argmin(scores,axis=1)
   ids[j:j+len(k)]=k
   error[j:j+len(k)]=scores[np.arange(len(k)),k]
  return ids,error
 a,w=param9();loc=np.searchsorted(levels,a)*255+np.clip(w,-127,127)+127
 improve(1);ids,errors=assign()
 while len(chosen)<k:
  n=len(chosen);m=min(n,k-n)
  # Split by the long axis of normalized parameter covariance, within each current group.
  for i in range(m):
   j=np.flatnonzero(ids==i)
   if len(j)<2:continue
   pv=np.stack((a[j]/256.,w[j]/32*(1.-a[j]/256.)),axis=1)
   w0=points[j,0]+points[j,2];mean=w0@pv/w0.sum();y=pv-mean
   axis=np.linalg.eigh((y.T*w0)@y)[1][:,-1]
   ids[j[y@axis>0]]=n+i
  for _ in range(passes):
   improve(n+m);updated,errors=assign()
   if np.array_equal(updated,ids):break
   ids=updated
 return np.asarray(chosen),ids
def costmap(a,w,newa,neww,grain):
 da=(newa-a)/256
 db=((256-newa)*neww-(256-a)*w)/8192.
 score=0
 for y in grain:
  x,p,z,g,f=y.T
  score+=.5*(x*db**2+2*p*da*db+z*da**2).sum()
 return float(score/np.log(2))
def test():
 train=obs('train')
 a,w=param9();cfg=[]
 assert w.min()>=-127 and w.max()<=127
 for horizon in (0,1,2,3,-1):
  h=train[horizon].copy()
  if horizon<0:
   h[:]=0;h[:,0]=h[:,2]=1
  q=loss(h)
  for k in ([16,64,256]if horizon in (-1,1,3)else[64]):
   chosen,idx=allocate(q,k,9)
   gate=ag[chosen];bias=ug[chosen]
   tag='p'+str(horizon)+'_'+str(k)
   write(tag,gate,bias,idx)
   result=dict(tag=tag,horizon=horizon,capacity=k,active=len(set(idx)),cost=costmap(a,w,gate[idx],bias[idx],[train[3]]),immediate=costmap(a,w,gate[idx],bias[idx],[train[1]]),diff=(gate[idx]!=a).sum(),changed=(bias[idx]!=w).sum(),compact=N*int(math.log2(k))//8+2*k)
   print(tag,len(set(idx)),round(result['cost']),round(result['immediate']),flush=True)
   cfg.append(result)
 save9('books',cfg)
 put(work9/'books.txt',''.join(f"{r['tag']} {r['capacity']}\n" for r in cfg))
def write(tag,gate,bias,idx):
 k=len(gate);assert k in (16,64,256)
 bits={16:4,64:6,256:8}[k]
 x=((idx.reshape(-1,1)>>np.arange(bits))&1).astype(np.uint8)
 buf=np.packbits(x.ravel(),bitorder='little').tobytes()
 data=np.uint8(np.searchsorted(levels,gate)).tobytes()+np.int8(bias).tobytes()+buf
 with (work9/(tag+'.pal')).open('wb')as f:f.write(data);f.flush();os.fsync(f.fileno())
if __name__=='__main__':test()
