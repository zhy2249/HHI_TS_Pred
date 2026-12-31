"""Historical array import. Nothing here invokes reference binaries."""
from base import *
def extract(i):
 r=read(P(os.environ['TT'])/'data/inputs_q.csv')[i]; name=r['case']
 base=P(os.environ['Q']);folder=base/('m1'if i<4 else'validation')/name
 rec=js(folder/'receipt.json');org=base/'materials/detail'/name
 for k,j in [('prices.npz','sha_prices'),('audit.csv','sha_audit')]:assert sha(org/k)==r[j]
 assert rec['table']==sha(folder/'paths.csv')and rec['hash']==r['stream']and rec['recon']==r['reconstruction']
 assert sha(folder/'region.bin')==r['sha_region']
 a=np.fromfile(folder/'region.bin','<i4');anchors=[];ptr=0
 while ptr<len(a):
  head=a[ptr:ptr+16];ptr+=16
  fr,x,y,w,h,qp,L,K=head[:8];b=a[ptr:ptr+7*w*h].reshape(-1,7);ptr+=7*w*h
  v=b[b[:,6],3];x1,y1=b[L,6]%w,b[L,6]//w
  assert v[L] and not np.any(v[L+1:]) and K==np.count_nonzero(v)
  outside=x1>=max(w//2,4) or y1>=max(h//2,4)
  anchors.append((fr,w,h,L,K,int(outside),int(v[L]<0),x,y))
 z=np.load(org/'prices.npz')['price'].T;vis=read(org/'audit.csv')
 # old identifier is for grouping already priced coincident coefficient vectors within a visit only
 b=np.loadtxt(folder/'paths.csv',delimiter=',',skiprows=1,dtype='i8',usecols=(0,1,2,3,4,11,12,15,16,17,18,22,23,24,20))
 h=np.loadtxt(folder/'paths.csv',delimiter=',',skiprows=1,dtype='u8',usecols=(25,))
 meta=[];pool=[];count=0;aliases=0;records=0
 for a in vis:
  u=int(a['visit']);j=int(a['id']);o=int(a['offset']);n=int(a['cand'])
  l,r0=np.searchsorted(b[:,0],[u,u+1]);assert r0-l==n
  mat=b[l:r0,2:14];assert np.array_equal(z[o:o+n],mat) and b[l,1]==j
  assert mat[0,0]==0
  fr,w,ht,L,K,valid,neg,x,y=anchors[j]
  assert fr==int(a['poc'])and L==int(a['L'])and K==int(a['K'])
  valididx=np.flatnonzero((mat[:,0]>=1)&(mat[:,0]<=3));records+=len(valididx)
  labels=h[l:r0][valididx]
  _,keep,bk=np.unique(labels,return_index=True,return_inverse=True)
  prove=mat[valididx][:,[1,5,6,7,8,9,10,11]]
  assert np.array_equal(prove,prove[keep][bk.reshape(-1)])
  use=valididx[sorted(keep)];aliases+=len(valididx)-len(keep)
  assert np.sum(mat[use,8]==0)==1
  v=mat[use]
  m=np.c_[v[:,[0,1,4,5,6,7,8,10,11]],b[l+use,-1]]
  assert np.all((m[:,1]>=0)&(m[:,1]<=3))
  meta.append([j,fr,w,ht,L,K,valid,neg,x,y,count,len(v),float(a['lam']),float(a['weight'])])
  count+=len(v);pool.append(m)
 pool=np.vstack(pool);meta=np.asarray(meta)
 assert np.allclose(np.bincount(meta[:,0].astype(int),meta[:,13]),1)
 np.savez_compressed(data/f'audit{i}.npz',meta=meta,pool=pool.T)
 row={**r,'identity_table':rec['table'],'ABCD':records+len(meta),'aliases':aliases,'retained':len(pool)}
 print(i,len(z),len(meta),len(pool),aliases,flush=True)
 return row
if __name__=='__main__':
 with ProcessPoolExecutor(3)as p:write('inputs_q',list(p.map(extract,range(6))),data)
