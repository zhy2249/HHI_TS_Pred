from core import *
import sys,ctypes as ct
solve=ct.CDLL(str(root/'lab/solver.so')).solve
solve.argtypes=[ct.c_int]*5+[ct.c_void_p]*4;solve.restype=ct.c_int
@lru_cache(100)
def columns(w,n,both):
 s=np.arange(n)[:,None]*4+np.arange(4)
 a=(2*(5*s+2*s*s+s//4+3)+1)%(1<<w)
 if w>1:a[:,2:]^=1
 if not both:a[:,2:]=0
 return np.bitwise_xor.reduce(a[:,None,:]*((np.arange(16)[:,None]>>np.arange(4))%2),axis=2)
def run(i,pick,pool,tests,trial=0,show=False):
 f=np.load(cache/f'design{i}_{pick}_{pool}.npz');grid=f['grid'];info=f['info']
 ep=np.load(data/f'epq{i}.npy');amount=[];saved=[]
 for N,W,both,beam,window in tests:
  for fr in range(3):
   idx=np.flatnonzero(ep[:,0]==fr)
   if not len(idx):continue
   assert np.all(np.diff(idx)==1)
   for start in range(0,len(idx),window or len(idx)):
    sel=idx[start:start+(window or len(idx))];v=np.ascontiguousarray(grid[sel]);n=len(v);z=np.array(ep[sel,2],dtype='i4')
    if trial==-1:z^=1
    if trial>0:z=np.random.default_rng(71200+trial*1000+fr*10+i+start).integers(2,size=n,dtype='i4')
    o=np.zeros(4);vis=np.zeros((n,2),'i4')
    ok=solve(n,W,N,both,beam,z.ctypes.data,v.ctypes.data,vis.ctypes.data,o.ctypes.data)
    if ok:
     cl,h=vis.T;use=cl==2;gross=int(use.sum());pa=v[np.arange(n),cl,h];gap,D,R,changes=pa.sum(0)
     assert np.max(abs(pa[:,0]-pa[:,1]-pa[:,2]))<1e-8 and abs(gap-o[0])<1e-7
     floor=v[np.arange(n),cl,:,0].min(1).sum()
     assert np.all(ep[sel[use],1]>0)
     # Independent closed form check: each parity uses one diagonal of past column masks
     a=columns(W,n,both)[np.arange(n),h];u=np.r_[0,np.where(use)[0]+1,n]
     diag=np.bitwise_xor.reduceat(np.r_[a,0],u[:-1]);y=np.zeros(gross,'i4')
     for d in range(min(gross,W)):y[d:]^=(diag[:gross-d]>>d)&1
     assert np.array_equal(y,z[use]&1)
     assert np.all(np.diff(u[:-1])>=N)
     if show and trial==0:
      for p in range(n):saved.append([i,fr,start,p,cl[p],h[p],z[p]&1,a[p],int(gross>gap),pa[p,1],pa[p,2]])
    else:gross=gap=D=R=changes=floor=0
    active=int(ok and gross>gap)
    amount.append(dict(i=i,pick=pick,pool=pool,N=N,W=W,KL=both,beam=beam,window=window,trial=trial,fr=fr,offset=start,n=n,blocks=1,feasible=ok,enabled=active,gross=active*gross,D=D*active,R=R*active,charge=active*gap,role=floor*active,changed=active*changes,work=int(o[1]),nodes=int(o[3]),edges=int(o[2]),visits=info[sel,1].sum(),old=info[sel,0].sum(),full=info[sel,2].sum(),save=active*(gross-gap)-1))
 if saved:np.savez_compressed(out/f'proof{i}.npz',steps=np.array(saved).T)
 return amount
def summarize(rows,frames=False):
 z={}
 for q in rows:
  key=list(q)[:10 if frames else 9];t=tuple(q[f]for f in key)
  if t not in z:z[t]={f:q[f]for f in key}
  r=z[t]
  for f in list(q)[11:]:r[f]=r.get(f,0.)+q[f]
 for r in z.values():
  x=100/int(Q(r['i'])['totalBits'])
  for k in ['gross','D','R','role','old','full','save','blocks']:r[k+'Pct']=x*r[k]
 return list(z.values())
def design(i):
 u=run(i,'first','D',it.product([2,3,4,5,6,8],[4,6,8,10],[0,1],[0],[0]))
 return summarize(u)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:g=list(ex.map(design,range(4)))
 write('design',sum(g,[]))
 for t in (0,1):
  for w in [4,6,8,10]:
   a=np.array([[b['savePct']for b in x if b['KL']==t and b['W']==w]for x in g])
   print(t,w,np.round(a.mean(0),4),np.round(a.min(0),4))
