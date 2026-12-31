from core import *
# The archive lists admissible prices, but suppresses some changed coefficient vectors.
# Build only answers we can certify at every fixed entry. Eligibility is inferred from K.
def prepare(args):
 i,pick=args;ep=np.load(data/f'epq{i}.npy');n=len(ep)
 bins=['A','B','B2','P4','P8','D'];seen=set()
 grid={k:np.full((n,3,16,4),1e30)for k in bins}
 info={k:np.zeros((n,4))for k in bins}
 for r,v,c in visits(i):
  j=int(r[0])
  if pick=='first'and j in seen:continue
  seen.add(j);assert np.array_equal(ep[j,[0,4,5]],r[[1,8,9]])
  q0=int(np.flatnonzero(v[:,6]==0)[0])
  ab=np.flatnonzero(v[:,0]==1);ab=ab[np.argsort(v[ab,2],kind='stable')]
  assert ab[0]==q0 or v[q0,2]==0
  alt=np.flatnonzero(v[:,0]>1);alt=alt[np.argsort(v[alt,2],kind='stable')]
  word=v[:,1]+4*(v[:,4]%2)+8*(v[:,3]%2)
  # Z0=any, Z1=wait not consuming, Z2=consume old first sign
  safe=(v[:,9]<r[4])&(r[6]==1)
  assert not r[6]or(ep[j,1]>=1 and (ep[j,2]&1)==r[7])
  safe[q0]=True
  classes=np.where(v[:,4]<5,1,np.where(safe,2,0))
  below=np.unique(np.r_[q0,ab[ab!=q0][:1]])
  for tag,ids0 in zip(bins,([q0],ab,below,np.r_[ab,alt[:4]],np.r_[ab,alt[:8]],np.arange(len(c)))):
   ix=np.array(ids0);base=ix[c[ix].argmin()];m=grid[tag][j];m[:]=1e30
   info[tag][j]=[c[q0]-c[base],len(ix),c[q0]-min(c),base==q0]
   # min cost for each emitted label with exact component prices
   d=(v[ix,7]-v[base,7])/r[12];b=(v[ix,8]-v[base,8])/32768
   val=np.column_stack([d+b,d,b,ix!=base])
   order=np.argsort(-val[:,0],kind='stable')
   m[0,word[ix[order]]]=val[order]
   order=order[classes[ix[order]]>0]
   m[classes[ix[order]],word[ix[order]]]=val[order]
   assert abs(m[0,:,0].min())<1e-9 and m[1:,:,0].min()<1e29
 assert len(seen)==n
 for k in bins:np.savez(cache/f'design{i}_{pick}_{k}.npz',grid=grid[k],info=info[k])
if __name__=='__main__':
 import sys
 rng=range(6) if 'all'in sys.argv else range(4)
 with ProcessPoolExecutor(4)as ex:list(ex.map(prepare,it.product(rng,['first','last'])))
