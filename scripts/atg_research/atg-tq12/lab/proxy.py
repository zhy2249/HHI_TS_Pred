from bench import *
# Use only the old DQ terminal deficit as price in the optimization; check against measured D and rate.
def prep(i,pick):
 ep=np.load(data/f'epq{i}.npy');n=len(ep)
 grid=np.full((n,3,16,4),1e30)
 seen=set();meta=[]
 for r,v,c in visits(i):
  j=int(r[0])
  if pick=='first'and j in seen:continue
  seen.add(j)
  q0=int(np.flatnonzero(v[:,6]==0)[0])
  assert v[q0,0]==1 and v[q0,2]==0 and np.min(v[:,2])>=0
  ix=np.flatnonzero(v[:,0]==1)
  k=v[ix,1]+4*(v[ix,4]%2)+8*(v[ix,3]%2)
  d=(v[ix,7]-v[q0,7])/r[12];b=(v[ix,8]-v[q0,8])/32768
  safe=(v[ix,9]<r[4])&(r[6]==1)
  safe[ix==q0]=True
  cls=np.where(v[ix,4]<5,1,np.where(safe,2,0))
  mat=np.column_stack([v[ix,2]/32768,d,b,ix!=q0])
  assert len(ix)==len(np.unique(k))
  g=grid[j];g[:]=1e30;g[0,k]=mat
  # role fixed to old K, drop all other options at a pending request
  g[(1 if r[5]<5 else 2),k[cls==(1 if r[5]<5 else 2)]]=mat[cls==(1 if r[5]<5 else 2)]
 return grid
def score(i,pick,tests):
 grid=prep(i,pick);ep=np.load(data/f'epq{i}.npy')
 res=[]
 for N,W,both,beam,window in tests:
  for fr in range(3):
   idx=np.flatnonzero(ep[:,0]==fr)
   if not len(idx):continue
   for start in range(0,len(idx),window or len(idx)):
    sel=idx[start:start+(window or len(idx))];v=np.ascontiguousarray(grid[sel]);n=len(v);z=np.array(ep[sel,2],dtype='i4')
    o=np.zeros(4);vis=np.zeros((n,2),'i4')
    ok=solve(n,W,N,both,beam,z.ctypes.data,v.ctypes.data,vis.ctypes.data,o.ctypes.data)
    if ok:
     cl,h=vis.T;use=cl==2;g=int(use.sum());pa=v[np.arange(n),cl,h];goal,D,R,ch=pa.sum(0)
     assert abs(goal-o[0])<1e-7
     assert np.all(ep[sel[use],1]>0)
     a=columns(W,n,both)[np.arange(n),h];u=np.r_[0,np.where(use)[0]+1,n]
     diag=np.bitwise_xor.reduceat(np.r_[a,0],u[:-1]);y=np.zeros(g,'i4')
     for d in range(min(g,W)):y[d:]^=(diag[:g-d]>>d)&1
     assert np.array_equal(y,z[use]&1)
    else:g=goal=D=R=ch=0
    active=int(g>goal and ok);x=100/int(Q(i)['totalBits'])
    res.append(dict(i=i,pick=pick,pool='priority',N=N,W=W,KL=both,beam=beam,window=window,trial=0,fr=fr,offset=start,n=n,blocks=1,feasible=ok,enabled=active,gross=active*g,D=D*active,R=R*active,charge=(D+R)*active,role=goal*active,changed=ch*active,work=int(o[1]),nodes=int(o[3]),edges=int(o[2]),visits=0,old=active*(g-goal)-1,full=max(0,g-D-R)-1,save=active*(g-D-R)-1))
 return summarize(res)
def cases(i):
 return score(i,'first',it.product([4,5,6,8],[6,8,10,12],[0,1],[0],[0]))
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:z=list(ex.map(cases,range(4)))
 for key in ['oldPct','savePct','fullPct']:
  for a in [0,1]:
   x=np.mean([[v[key]for v in l if v['KL']==a]for l in z],axis=0).reshape(4,4);print(key,a,np.round(x,4))
 write('pilot_proxy',sum(z,[]))
