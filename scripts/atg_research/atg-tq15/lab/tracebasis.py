"""Construct projections on saved prediction arrays. No inverse transform and no stream."""
from square import *
from shape import fields
@lru_cache(None)
def cosine(n):
 j=np.arange(n);c=np.sqrt(2/n)*np.cos(np.pi/n*j[:,None]*(j+.5));c[0]=1/np.sqrt(n);return c
def project(v):
 n,H,W=v.shape
 return ((cosine(H)@v.astype(float))@cosine(W).T)*(32/np.sqrt(H*W))
def signals(p):
 z=np.pad(p,((0,0),(1,1),(1,1)),mode='edge')
 dx=(z[:,1:-1,2:]-z[:,1:-1,:-2])*.5
 dy=(z[:,2:,1:-1]-z[:,:-2,1:-1])*.5
 lap=(z[:,1:-1,2:]+z[:,1:-1,:-2]+z[:,2:,1:-1]+z[:,:-2,1:-1]-4*p)/4
 yield p-p.mean((1,2),keepdims=True);yield dx;yield dy;yield lap
def build(i):
 b=batch(i);items=[];ids0=[];maps=[];verify=[];post=[]
 for a,p,r,q,raw,e,f in fields(point(i),True):
  ok=(a[:,[11,15,16]]==0).all(1)
  if not ok.any():continue
  a,p,r,q,e,f=[x[ok]for x in (a,p,r,q,e,f)];n,H,W=p.shape
  xy=stencil(W,H)[0];order=xy[:,0]+W*xy[:,1];m=np.arange(W*H)[None,:]<=a[:,6,None]
  def pack(y):return y.reshape(n,-1)[:,order][m]
  scale=np.ldexp(np.ones(len(a)),-0)
  maps.append(np.column_stack([pack(project(x))for x in signals(p)]));ids0.append(pack(q));items.append(a[:,6])
  verify.append(pack(project(e)));post.append(pack(project(f)))
 assert np.array_equal(b['o'],np.concatenate(ids0))
 assert np.array_equal(b['L'],np.concatenate(items))
 for key,vec in [('err',verify),('post',post)]:
  delta=abs(b[key]-np.concatenate(vec));assert delta.max()<.001,(key,delta.max(),np.mean(delta))
 a=np.concatenate(maps)
 quant=np.clip(np.rint(16*a/b['g'][:,None]),-64,64).astype('i1')
 np.savez_compressed(data/f'gradient{i}.npz',u=quant.T)
 return i,len(a)
if __name__=='__main__':
 ii=ids('learn','select')if 'all'not in sys.argv else ids()
 with ProcessPoolExecutor(3)as ex:
  for t in ex.map(build,ii):print(t,flush=True)
