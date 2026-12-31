from bench import *
# Spend one full observation on at most the closest terminal; remaining terminals use existing DQ prices.
def pack(i,pick,prices):
 ep=np.load(data/f'epq{i}.npy');n=len(ep);z={k:np.full((n,3,16,4),1e30)for k in prices}
 meta={k:np.zeros((n,5))for k in prices};seen=set()
 for r,v,c in visits(i):
  j=int(r[0])
  if pick=='first'and j in seen:continue
  seen.add(j)
  q0=int(np.flatnonzero(v[:,6]==0)[0]);ix=np.flatnonzero(v[:,0]==1);ix=ix[np.argsort(v[ix,2],kind='stable')]
  assert v[q0,2]==0 and q0 in ix
  h=v[ix,1]+4*(v[ix,4]%2)+8*(v[ix,3]%2)
  safe=(v[ix,9]<r[4])&(r[6]==1);safe[ix==q0]=True
  cls=np.where(v[ix,4]<5,1,np.where(safe,2,0))
  for k in prices:
   best=np.flatnonzero(ix!=q0)[:1]
   test=(v[ix,2]<=k*32768) if k>=0 else np.isin(np.arange(len(ix)),best)
   test|=ix==q0
   score=np.where(test,c[ix]-c[q0],v[ix,2]/32768)
   base=ix[score.argmin()]
   mat=np.column_stack([score-score.min(),(v[ix,7]-v[base,7])/r[12],(v[ix,8]-v[base,8])/32768,ix!=base])
   assert len(ix)==len(np.unique(h))
   g=z[k][j];g[:]=1e30;g[0,h]=mat
   for cl in [1,2]:g[cl,h[cls==cl]]=mat[cls==cl]
   meta[k][j]=[c[q0]-c[base],test.sum(),c[q0]-min(c[ix]),c[q0]-min(c),len(ix)]
 return z,meta
def hybrid(i,pick,tests,prices):
 grid,meta=pack(i,pick,prices)
 ep=np.load(data/f'epq{i}.npy');rows=[]
 for k in prices:
  for N,W,both,beam,window in tests:
   for fr in range(3):
    idx=np.flatnonzero(ep[:,0]==fr)
    if not len(idx):continue
    for start in range(0,len(idx),window or len(idx)):
     sel=idx[start:start+(window or len(idx))];v=np.ascontiguousarray(grid[k][sel]);n=len(v);z=np.array(ep[sel,2],dtype='i4')
     o=np.zeros(4);vis=np.zeros((n,2),'i4')
     ok=solve(n,W,N,both,beam,z.ctypes.data,v.ctypes.data,vis.ctypes.data,o.ctypes.data)
     if ok:
      cl,h=vis.T;use=cl==2;g=int(use.sum());pa=v[np.arange(n),cl,h];goal,D,R,ch=pa.sum(0)
      assert abs(goal-o[0])<1e-7 and np.all(ep[sel[use],1]>0)
      a=columns(W,n,both)[np.arange(n),h];u=np.r_[0,np.where(use)[0]+1,n]
      diag=np.bitwise_xor.reduceat(np.r_[a,0],u[:-1]);y=np.zeros(g,'i4')
      for d in range(min(g,W)):y[d:]^=(diag[:g-d]>>d)&1
      assert np.array_equal(y,z[use]&1)
     else:g=goal=D=R=ch=0
     active=int(g>goal and ok);x=100/int(Q(i)['totalBits'])
     rows.append(dict(i=i,pick=pick,pool=f'H{k}',N=N,W=W,KL=both,beam=beam,window=window,trial=0,fr=fr,offset=start,n=n,blocks=1,feasible=ok,enabled=active,gross=active*g,D=D*active,R=R*active,charge=(D+R)*active,role=goal*active,changed=ch*active,work=int(o[1]),nodes=int(o[3]),edges=int(o[2]),visits=meta[k][sel,1].sum(),old=active*(g-goal)-1,full=meta[k][sel,0].sum(),save=active*(g-D-R)-1))
 return summarize(rows)
def ref(i):
 return hybrid(i,'first',[(4,12,1,0,0),(4,10,1,128,0),(5,8,1,64,0),(6,6,0,0,128)],[-1,1,2,4,8])
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:r=list(ex.map(ref,range(4)))
 write('hybrid_dev',sum(r,[]))
 for j in range(5):
  print(r[0][j*4]['pool'],np.mean([x[j*4]['visits']/x[j*4]['n']-1 for x in r]),np.mean([[a['savePct']for a in x[j*4:(j+1)*4]]for x in r],0))
