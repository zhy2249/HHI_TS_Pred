"""Timing of the pure parity/address reduction on stored coordinate arrays. Not a codec run."""
from core import *
import ctypes as ct,time,platform
def quantities(i):
 u=[]
 for a,x,r,q,*_ in chunks(i):
  k=a[:,7]>=5
  if not np.any(k):continue
  n,h,w=q.shape
  z=abs(q[k].reshape(sum(k),-1)[:,scan(w,h)])
  b,j=np.where(z!=0);count=np.count_nonzero(z,axis=1);mag=z[b,j]
  assert np.array_equal(count,a[k,11])and mag.max()<=65535
  x=mag%2;off=count.cumsum()-count
  s=np.bitwise_xor.reduceat(x*(1+j%2),off);l=np.bitwise_xor.reduceat(x*(1+j%3),off)
  I=a[k,5];ans=np.where(I==1,l^s,(l%2)*2+l//2)
  v=s+4*l+16*ans+64*(count>=np.where(I,16,7))
  u.append((count,j,mag,I,v))
 count,j,mag,I,v=map(np.concatenate,zip(*u))
 return np.r_[0,count.cumsum()].astype('u4'),j.astype('u2'),mag.astype('u2'),I.astype('u1'),v.astype('u1')
def timing():
 names={t['base']:t for t in read(data/'history.csv')};out1=[]
 lib=ct.CDLL(str(root/'lab/count.so'));lib.cross.argtypes=[ct.c_uint]+[ct.c_void_p]*5;lib.cross.restype=ct.c_uint64
 for i,t in rows.items():
  off,j,mag,a,v=quantities(i);q=np.zeros_like(v);args=(len(a),*[x.ctypes.data for x in [off,j,mag,a,q]])
  check=int(lib.cross(*args));assert np.array_equal(q,v)
  R=max(4,2000000//len(j));times=[]
  for b in range(11):
   before=time.thread_time_ns()
   for _ in range(R):lib.cross(*args)
   times.append((time.thread_time_ns()-before)/R)
  med=float(np.median(times));old=names.get(t['stream_sha']);sec=(float(old['cpu0'])+float(old['cpu1']))*.5 if old else 0
  out1.append(dict(i=i,case=t['case'],blocks=len(v),positions=len(j),sum=check,repeats=R,p10=np.quantile(times,.1),median=med,p90=np.quantile(times,.9),nsPerEntry=med/len(j),historyCPU=sec if sec else '',scaled=100*med*1e-9/sec if sec else ''))
 write('kernel',out1,dir=root)
 vals=[t['scaled']for t in out1 if t['scaled']!='']
 print(len(vals),np.mean(vals),np.median(vals),max(vals),sum(t['positions']for t in out1),np.median([t['nsPerEntry']for t in out1]))
if __name__=='__main__':timing()
