from prefix import *
def extra(q):
 i=q['i'];k=q['case'];a=[];cs=np.zeros((2,1362),'i8')
 for j in range(32):
  x,h,src=obtain(q,j)
  corr=((x['c']>=711)&(x['c']<789))|((x['c']>=1125)&(x['c']<1203))
  axes=(x['phase']==6)&(x['plane']==1)&corr&(x['axis']<=2)&(x['axis']>0)
  body=(x['phase']==8)&(x['plane']==1)&(x['position']>0)
  r=x[axes|body]
  z=np.where(body)[0]
  start=np.flatnonzero((x['kind'][z]==0)|((x['kind'][z]==1)&(x['edge'][z]>0)))
  cs[0]+=np.bincount(x['c'][axes],minlength=1362)
  cs[1]+=np.bincount(x['c'][~axes&(x['c']<1362)],minlength=1362)
  def reduced(q):
   v=x[q];s=(v['fast'].astype('i4')-v['slow'].astype('i4'))
   off=np.searchsorted([-8192,-4096,-2048,-1024,-512,-256,0,256,512,1024,2048,4096,8192],s)
   fast=v['fast']//1024;slow=v['slow']//1024
   r=v['r'].astype(int)
   return np.column_stack([off,fast,slow,(v['rate']>>4),v['rate']&15,v['weight']&7,r,v['c'],v['truth']])
  a.append((reduced(np.flatnonzero(axes)),reduced(z),np.diff(np.r_[0,z])>1))
 x=np.vstack([r[0]for r in a]);y=np.vstack([r[1]for r in a])
 v=np.load(data/f'L{i}.npz');p=np.load(data/f'P{i}.npz')
 assert np.array_equal(x[:,8],p['truth']) and np.array_equal(x[:,6],p['r'])
 idx=np.cumsum(v['n'],dtype=int)-v['n'];mark=v['m'];ed=v['edge']
 assert len(y)==sum(v['n'].astype(int))and np.array_equal(y[idx,7],v['ctx'])
 assert np.array_equal(v['cost'],np.add.reduceat(lut[y[:,6],y[:,8]],idx))
 np.savez_compressed(data/f'E{i}.npz',axes=x[:,:6].astype('u1'),state=y[:,:6].astype('u1'),pr=y[:,6].astype('i2'),cls=y[:,7].astype('i2'),truth=y[:,8].astype('u1'))
 print(i,flush=True)
 return cs
if __name__=='__main__':
 with cf.ProcessPoolExecutor(4)as ex:r=list(ex.map(extra,low))
 np.save(data/'pc.npy',np.stack(r))
 print(np.flatnonzero((sum(r)>0).all(0)))
