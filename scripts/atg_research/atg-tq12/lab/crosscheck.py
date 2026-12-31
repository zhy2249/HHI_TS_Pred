from bench import *
from certify import column
def checkset(i):
 # Compare cost tables at each entry from raw candidate columns and independently group-visiting.
 ep=np.load(data/f'epq{i}.npy');cases=['P4','D']
 arrays={p:load for p in cases for load in [np.load(cache/f'design{i}_first_{p}.npz')['grid']]}
 seen=set();ex=[0,0];rows=[]
 for r,v,c in visits(i):
  j=int(r[0])
  if j in seen:continue
  seen.add(j);t=int(r[1])
  ac=[(int(a[2]),k)for k,a in enumerate(v)if a[0]>1];ac.sort()
  pool=[k for k,a in enumerate(v)if a[0]==1]+[u for _,u in ac[:4]]
  for p,ids0 in zip(cases,[pool,range(len(v))]):
   costs=np.full((3,16),1e30);base=min(c[x] for x in ids0)
   for x in ids0:
    a=v[x];tag=int(a[1]+4*(a[4]&1)+8*(a[3]&1));d=c[x]-base
    costs[0,tag]=min(costs[0,tag],d)
    s=1 if a[4]<5 else 2 if a[6]==0 or (r[6]==1 and a[9]<r[4]) else 0
    costs[s,tag]=min(costs[s,tag],d)
   assert np.max(np.abs(costs-arrays[p][j,:,:,0]))<1e-6
 for p in cases:
  a=run(i,'first',p,[(4,12,1,0,0)],show=True)
  (out/f'proof{i}.npz').rename(out/f'proof_{p}{i}.npz')
  # Retain B separately. Reconstruct all charged check equations in chronological order.
  tr=np.load(out/f'proof_{p}{i}.npz')['steps'].T
  for m in a:
   fr=m['fr'];ids0=np.flatnonzero(ep[:,0]==fr);z=tr[tr[:,1]==fr];par=0;b=0;d=0.
   if m['feasible']:
    assert len(ids0)==len(z)
    for pos,j in enumerate(ids0):
     q=z[pos];h=int(q[5]);cls=int(q[4])
     y=arrays[p][j,cls,h];d+=y[0];assert abs(y[0]-q[9]-q[10])<1e-6
     par^=column(pos,h)
     if cls==2:
      assert par%2==int(ep[j,2])%2 and ep[j,1]>0
      par//=2;b+=1
    assert abs(max(0,b-d)-1-m['save'])<1e-6
   rows.append(dict(i=i,fr=fr,pool=p,entries=len(ids0),feasible=m['feasible'],visible=b,hidden=m['gross'],save=m['save']))
 run(i,'first','B',[(4,12,1,0,0)],show=True)
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:x=list(ex.map(checkset,range(6)))
 write('consistency',sum(x,[]))
