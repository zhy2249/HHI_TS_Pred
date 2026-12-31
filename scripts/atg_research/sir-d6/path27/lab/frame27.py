from twentyseven import *
import numpy as np
from reach27 import reachable
def read(part='train'):
 s=np.fromfile(work27/(part+'.moment'),'<f8').reshape(384,6482)
 a=s[:,:6400].reshape(384,80,80)
 assert np.array_equal(a,a.transpose(0,2,1))and np.isfinite(s).all()
 # axes [read, zero offset, zero retention, one offset, one retention], then channel
 return a,s[:,6400:6480],s[:,6480]
def expand(x):
 x=np.asarray(x).astype(float);z=x.copy()
 for j in [1,3]:z[...,j]=x[...,j]*(1-x[...,j+1]/256)
 return z
def old():
 x=np.fromfile(work24/'Joint24.bin','u1')
 token=x[6400:9248].view('<u2')
 headers=x[9248:12320].reshape(384,8);codes=x[12704:18848].reshape(384,2,8)
 groups=x[12320:12704]
 table=x[18848:19360].reshape(16,2,16)
 unpack=lambda z:np.stack([z&15,z>>4],axis=-1).reshape(*z.shape[:-1],16)
 r=(unpack(headers).astype(int)-7);v=unpack(codes)
 assert r.min()>=-7 and r.max()<=7
 x=np.zeros((384,16,5),int);x[:,:,0]=r
 for y in (0,1):
  k=(groups>>(4*y))&15
  x[:,:,1+y*2]=table[k[:,None],0,v[:,y]].view('i1')
  x[:,:,2+y*2]=table[k[:,None],1,v[:,y]]
 return token,x
def to_matrix(v):return np.ascontiguousarray(v.transpose(0,2,1).reshape(-1,80))
def to_channel(v):return np.ascontiguousarray(v.reshape(-1,5,16).transpose(0,2,1))
def delta(a,b):return to_matrix(expand(a)-expand(b))
def lag(save=True):
 rows=[]
 for part in ['train','select']:
  m=tab27('metric_'+part);ref={r['i']:r for r in tab27(part+'_mark')}
  assert len(m)==len(ref)and all(all(r[k]==ref[r['i']][k] for k in ('digest','n','writes')) for r in m)
  W,b,n=read(part)
  missing=reachable(False)[0];assert (W[missing,48:]==0).all()
  assert (W.diagonal(axis1=1,axis2=2)>=0).all()
  for cfg in ('LB','RA','all'):
   x=[r for r in m if cfg=='all'or co[r['i']]['cfg']==cfg]
   sums=lambda k:sum(float(r[k])for r in x)
   w=[sums('all'+str(i))for i in range(5)]
   y={k:sum(sums(k+str(i))for i in range(5))for k in ['slot','context','task']}
   rows.append(dict(part=part,cfg=cfg,n=len(x),samples=int(sums('samples')),positions=int(sums('lag')),overlap=int(sums('repeats')),**{f'p{i}':100*a/sum(w)for i,a in enumerate(w)},**{k:100*u/sum(w)for k,u in y.items()}))
 if save:save27('lag',rows)
 return rows
if __name__=='__main__':
 tok,x=old();print(x.min((0,1)),x.max((0,1)))
 for part in ('train','select'):
  w,b,s=read(part)
  print(part,w.shape, s.sum(),np.einsum('sii->i',w).reshape(5,16).sum(1))
 for q in lag():print(q['part'],q['cfg'],q['samples'],q['task'])

