"""Only legacy scalar costs; cross-check original receipts, independent repeated entries and paired words."""
from dataset import *
def pick(i):
 J=P(os.environ['J']);name=row(i)['case']
 p=J/'orb_eval'/name;d=J/'orbit'/name
 q=read(data/'inputs_q.csv')[i]
 md0,md=js(d/'receipt.json'),js(p/'receipt.json')
 assert md0['input']==md['hash']==q['stream'] and md['ok']
 assert sha(p/'shadow.csv')==md['shadow']and sha(d/'costs.csv')==md0['cost']
 X=np.loadtxt(d/'costs.csv',skiprows=1,delimiter=',');Y=np.loadtxt(p/'shadow.csv',skiprows=1,delimiter=',')
 y=np.load(p/'joint.npz')['v']
 y=y[np.argsort(y[:,0],kind="stable")]
 assert np.array_equal(X[X[:,11]>=0],y[:,:26])
 sizes=np.loadtxt(d/'sizes',dtype=int);start=np.r_[0,np.cumsum(sizes)]
 assert len(X)==start[-1]
 v=defaultdict(set)
 for j in np.flatnonzero(Y[:,4]==0):
  t=int(Y[j,0])-1;z=Y[j:j+sizes[t]];a=X[start[t]:start[t+1]]
  assert np.array_equal(z[:,6],a[:,16]) and np.array_equal(z[:,2],a[:,15])and np.array_equal(z[:,4],np.arange(len(z)))
  v[t].add(tuple(z[:,5]))
 arr=[];lo=[];hi=[];nb=[]
 for j,n in enumerate(sizes):
  assert j in v
  z=np.array(sorted(v[j]))[:,1:];a=X[start[j]+1:start[j+1]]
  assert (n-1)%7==0
  x=z/a[:,15]+a[:,14]
  g=x[:,::7].min(1)[:,None]-x
  lo.extend(g.min(0));hi.extend(g.max(0));arr.extend(g.mean(0));nb.extend([len(z)]*(n-1))
 assert np.allclose(y[:,26:29],np.array([arr,lo,hi]).T,atol=1e-8)
 z=y.reshape(-1,7,31);a=z[:,0,:].astype('i8')
 assert np.all(z[:,:,11]==[0,8,10,11,12,13,14])
 for k in (0,1,2,3,4,5,6,7,8,9,10,12,13,15,17,18,19,20,21,22,23,24,25):assert (z[:,:,k]==z[:,0:1,k]).all()
 assert np.max(abs(y[:,14]*32768-np.round(y[:,14]*32768)))<1e-6
 # terminal parity of each sublattice implies total parity
 bad=((a[:,10]%2 ^ a[:,10]//2)!=a[:,17]%2)
 print(i,len(z),len(sizes),'bad',bad.sum(),np.unique(a[bad,19],return_counts=True))
 actual=np.load(data/f'epq{i}.npy')
 rootIdx=(a[:,24]==-1);first=a[rootIdx]
 assert np.array_equal(first[:,2:4],actual[actual[:,0]==0,4:6])
 x,o,l,w,d0,fr,In,ty,A=inp(i);u,e,j=coords(l)
 sc=(np.bincount(u,abs(o)*(j%2==0)).astype(int)%2+2*(np.bincount(u,abs(o)*(j%2==1)).astype(int)%2))
 assert np.array_equal(sc[fr==0],first[:,10]) and np.array_equal(l[fr==0],first[:,12])
 m=a[:,[0,4,5,6,7,10,12,13,17,18,19,20,21,22,24,25,30]]
 # add last known original amplitude only for projected diagnostics
 G=z[:,:,26:29]
 np.savez_compressed(data/f'orbit{i}.npz',meta=m.T.astype('i4'),rate=np.rint(z[:,:,14]*32768).T.astype('i4'),lam=z[:,0,15],dist=z[:,:,29].T,raw=z[:,:,16].T.astype('i4'),lo=G[:,:,1].T,hi=G[:,:,2].T)
 return dict(i=i,case=name,tu=len(sizes),paths=len(z),items=len(y),obs=len(Y),parityMismatch=bad.sum(),old=md['hash'],cost=md0['cost'],shadow=md['shadow'],ledger=sha(p/'joint.npz'))
if __name__=='__main__':
 from collections import defaultdict
 write('orbit_inputs',[pick(i) for i in range(4)],data)
