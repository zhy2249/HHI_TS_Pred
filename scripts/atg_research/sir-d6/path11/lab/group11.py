from kernel11 import solve
from eleven import *
import numpy as np
import math
P=64
def readx(part,off):
 for item in tab11('packets_'+part):
  i=item['i'];z=np.fromfile(work11/f'{i}_{off}.group',dtype='f8').reshape(49,P+P*P+2)
  h=z[:,P:-2].reshape(49,P,P)
  assert z[:,-1].sum()==int(item['n'])
  yield i,z[:,:P],h+np.tril(h,-1).swapaxes(1,2),z[:,-2]
def design(off):
 G=np.zeros((49,P));H=np.zeros((49,P,P))
 for i,g,h,_ in readx('train',off):
  G+=g;H+=h
 if off==0:assert np.isfinite(H).all()
 params=[];names=[]
 for key,a,b in [('base',0,8),('terms',8,16),('x',16,32),('a',0,16),('b',8,32),('full',0,32)]:
  for time in [6,12,0]:
   for penalty in ([.05,.5,1.]if key in ['a','x','full']else [.5]):
    ix=np.array([k for k in range(P)if a<=k%32<b and (not time or time==6 and k<32 or time==12 and k>=32)])
    vals=np.zeros_like(G);vals[:,ix]=solve(H[:,ix[:,None],ix],G[:,ix],penalty)
    names.append(dict(id=len(names),off=off,part=key,time=time,lam=penalty,n=len(ix)))
    params.append(vals)
 return names,np.stack(params)
def test(off):
 info,X=design(off);pts=[];groups=[]
 for i,g,h,base in readx('select',off):
  meta=co[i];k=100/int(meta['bits'])
  a=np.einsum('rtj,tj->rt',X,g)*k/math.log(2);d=np.einsum('rtj,tjk,rtk->rt',X,h,X)*k/math.log(2)
  for n,r in enumerate(info):
   aa=a[n].sum();dd=d[n].sum()
   pts.append(dict(i=i,seq=meta['seq'],cfg=meta['cfg'],qp=meta['qp'],**r,signal=aa,curv=dd,loss=base.sum()*k,own=aa-dd/2,net=aa-dd/2-base.sum()*k))
   for task in range(49):
    groups.append(dict(i=i,id=r['id'],t=task,seq=meta['seq'],cfg=meta['cfg'],signal=a[n,task],curv=d[n,task],loss=base[task]*k))
 save11(f'group{off}_points',pts)
 ag=report(pts,['signal','curv','loss','own','net'],list(info[0]))
 save11(f'group{off}_score',ag)
 save11(f'group{off}_classes',report(groups,['signal','curv','loss'],['id','t']))
 for c in ('LB','RA'):
  print(c,'off',off,*[(r['id'],r['part'],r['time'],r['lam'],round(r['net'],4))for r in sorted([v for v in ag if v['cfg']==c],key=lambda u:-u['net'])[:5]])
 with (work11/f'group{off}.bin').open('wb')as f:X.astype('f').tofile(f);f.flush();os.fsync(f.fileno())
if __name__=='__main__':
 for k in sys.argv[1:]:test(int(k))

