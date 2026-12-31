from nine import *
import numpy as np
L=16;Z=2182;N=Z*L;K=3056
levels=np.array([0,2,4,8,16,32,64,128,192,224,240,248,252,254,255])
def param9():
 raw=(wk/'Fold16.bin').read_bytes();assert sha(wk/'Fold16.bin')=='9fb3a74147b4fc8e555e1d6bf80654913ea68a75411da325b1d06f2fb42c7610'
 a=np.frombuffer(raw,np.uint8,count=N//2)
 k=np.stack((a&15,a>>4),axis=1).reshape(-1)
 w=np.frombuffer(raw,np.int8,offset=N//2+K//2+16*K,count=N).astype(int)
 return levels[k],w
def obs(part):
 return sum(np.fromfile(work9/('obs_'+part+str(i)+'.f64'),np.float64).reshape(4,N,5)for i in [0,1])
def check():
 a,w=param9();bins=[]
 print('pairs',len(set(zip(a,w))),np.bincount(a)[levels])
 for part in ['train','select']:
  q=tab9('observed_'+part)
  r={v['i']:v for v in tab8('match_'+part)if v['label']=='Proj4'}
  assert len(q)==len(r)
  for z in q:
   v=r[z['i']];assert all(z[k]==v[k]for k in ['digest','cost','n','frames','paths'])
  f=obs(part);weight=f[0,:,0]
  assert sum(weight)==L*sum(int(z['paths'])for z in q)
  total=f[3,:,0].sum();assert np.all(f[3,:,0]>=f[1,:,0]-1.e-12)
  for tau in [0,1,2,3]:
   h=f[tau,:,0]
   items=h.reshape(-1,L).sum(-1)
   c=np.cumsum(np.sort(items)[::-1]);print(part,tau,'rows:',(items>0).sum(),'sum',round(h.sum(),3),'pct of full',round(100*h.sum()/total,3),'95% covered',np.searchsorted(c,.95*c[-1])+1)
   for b in range(L):
    if tau==3:
     bins.append(dict(part=part,coord=b,read1=f[1,b::L,0].sum(),read075=f[2,b::L,0].sum(),readall=h[b::L].sum(),fraction=h[b::L].sum()/total,immediate=f[1,b::L,0].sum()/h[b::L].sum(),coverage=(h[b::L]>0).sum(),loss_erase=.5*f[3,b::L,2].sum()/np.log(2)))
  print('delay %',np.round([100*r['immediate']for r in bins[-L:]],1))
 save9('depth',bins)
if __name__=='__main__':check()
