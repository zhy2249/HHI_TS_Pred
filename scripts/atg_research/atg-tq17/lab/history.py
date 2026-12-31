from core import *
import zipfile,io
# Reuse the original per-visit bounds and actual changed coordinates from the old released tables.
p=P(os.environ['B14'])/'TQ14-materials.zip'
assert sha(p)=='b8da8d92e0802b6387f653662c49236f79ecf60e167bbfc2adfdd9f66b697f1f'
with zipfile.ZipFile(p)as ar:
 for i,q in enumerate(read(data/'inputs_q.csv')):
  d=P(os.environ['Q'])/('m1'if i<4 else 'validation')/q['case']
  assert sha(d/'region.bin')==q['sha_region']
  f=np.fromfile(d/'region.bin','i4');j=0;info=[]
  while j<len(f):
   h=f[j:j+16];j+=16;size=h[3]*h[4]
   v=f[j:j+size*7].reshape(-1,7);j+=size*7
   y=abs(v[v[:,6],3]);k=np.arange(size);s=np.bitwise_xor.reduce((y%2)*(1+k%2))
   l=np.bitwise_xor.reduce((y%2)*(1+k%3))
   info.append([s,l,h[8],h[15],h[0],sum(y),np.count_nonzero(y)])
  Z=np.load(io.BytesIO(ar.read(f'TQ14/data/rows{i}.npz')))
  a,m=Z['a'].T,Z['m'];info=np.asarray(info)
  t=m[:,0].astype(int);assert np.array_equal(m[:,2],info[t,0])and np.array_equal(m[:,3],info[t,3])
  v=(m[:,3]>=5)
  use=np.repeat(v,m[:,6].astype(int))&(a[:,0]<=3)
  X=a[use];s=m[v];sizes=np.add.reduceat((a[:,0]<=3).astype(int),m[:,5].astype(int))[v]
  X=X[:,[0,1,5,6,7,8,10,11,12,13]]
  assert len(X)==sizes.sum()
  np.savez_compressed(data/f'real{i}.npz',x=X.astype('i4').T,n=sizes,u=info[t[v]],w=s[:,8],lam=s[:,7])
  print(i,len(X),len(s))
