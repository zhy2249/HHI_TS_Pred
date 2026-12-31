from core import *
import ctypes as ct,sys
dp=ct.CDLL(str(root/'lab/frontier.so')).bill;dp.restype=None
dp.argtypes=[ct.c_int]*4+[ct.c_void_p]*4
def generate(i,pool='all',pick='first'):
 ep=np.load(data/f'epq{i}.npy');n=len(ep)
 val=np.full((n,16,4),1e30);m0=np.zeros(n);work=np.zeros(n)
 seen=set()
 for r,v,c in visits(i):
  j=int(r[0])
  if pick=='first'and j in seen:continue
  seen.add(j);assert np.array_equal(ep[j,[0,4,5]],r[[1,8,9]])
  h0=int(np.flatnonzero(v[:,6]==0)[0])
  ab=np.where(v[:,0]==1)[0]
  if pool=='ab':idx=ab
  elif pool=='ab2':idx=ab[np.argsort(v[ab,2],kind='stable')[:2]]
  elif pool.startswith('p'):
   idx=np.r_[ab,np.where(v[:,0]>1)[0][np.argsort(v[v[:,0]>1,2],kind='stable')[:int(pool[1:])]]]
  else:idx=np.arange(len(v))
  assert h0 in idx
  base=idx[c[idx].argmin()];m0[j]=c[h0]-c[base];work[j]=len(idx)
  d=(v[:,7]-v[base,7])/r[12];b=(v[:,8]-v[base,8])/32768
  val[j]=1e30
  k=v[:,1]+4*(v[:,4]%2)+8*(v[:,3]%2)
  for t in idx:
   if c[t]-c[base]<val[j,k[t],0]:val[j,k[t]]=[c[t]-c[base],d[t],b[t],t!=base]
 assert len(seen)==n and np.allclose(val[:,:,0].min(1),0)
 np.savez(cache/f'grid{i}_{pool}_{pick}.npz',val=val,m=m0,w=work)
def loadgrid(i,pool,pick):
 file=cache/f'grid{i}_{pool}_{pick}.npz'
 if not file.exists():generate(i,pool,pick)
 d=np.load(file);return d['val'],d['m'],d['w']
def evalcase(i,pool,pick,tests,window=0,trial=0):
 ep=np.load(data/f'epq{i}.npy');n=len(ep);grid,m,w=loadgrid(i,pool,pick)
 full=[]
 for fr in range(3):
  idx=np.where(ep[:,0]==fr)[0];assert np.all(np.diff(idx)==1)
  if not len(idx):continue
  for start in range(0,len(idx),window or len(idx)):
   sel=idx[start:start+(window or len(idx))];v=np.ascontiguousarray(grid[sel]);z=np.ascontiguousarray(ep[sel,1]);x=np.ascontiguousarray(ep[sel,2])
   if trial==-1:x=x^1
   if trial>0:x=np.random.default_rng(71200+trial*1000+fr*10+i+start).integers(2,size=len(x),dtype='i4')
   for N,W,mask in tests:
    o=np.zeros(9);dp(len(v),W,N,mask,z.ctypes.data,x.ctypes.data,v.ctypes.data,o.ctypes.data)
    gross,gap,D,R,count,changed,carried,waiting,work=o
    ok=gross>gap
    if ok:assert abs(gap-R-D)<1e-6
    full.append(dict(i=i,pool=pool,pick=pick,window=window,trial=trial,fr=fr,offset=start,tu=len(sel),N=N,W=W,full=mask,enabled=int(ok),saved=gross*ok,d=D*ok,r=R*ok,paid=(gross-gap)*ok-1.,carriers=carried,waiting=waiting,changed=count*ok,work=work,prices=w[sel].sum(),eligible=gross,aux=m[sel].sum()))
 return full
def reduce0(s,keys):
 rows={}
 for r in s:
  k=tuple(r[f]for f in keys.split())
  if k not in rows:rows[k]={f:r[f]for f in keys.split()}
  a=rows[k]
  for f in 'tu enabled saved d r paid carriers waiting changed work prices eligible aux'.split():a[f]=a.get(f,0)+r[f]
  a['fees']=a.get('fees',0)+1
 for a in rows.values():
  for f in ['paid','saved','d','r','aux','eligible']:a[f+'Pct']=a[f]*100/int(Q(a['i'])['totalBits'])
 return list(rows.values())
def screen(i):
 tests=list(it.product([2,3,4,5,6,8,10,12,16],[1,2,4,6,8],[0,1]))
 return reduce0(evalcase(i,'all','first',tests),'i N W full')
if __name__=='__main__' and 'screen'in sys.argv:
 with ProcessPoolExecutor(4)as ex:r=list(ex.map(screen,range(4)))
 write('screen',sum(r,[]))
 for u in range(2):
  for W in [1,2,4,6,8]:
   v=np.array([[b['paidPct']for b in a if b['full']==u and b['W']==W]for a in r])
   print(u,W,np.round(v.mean(0),4))
