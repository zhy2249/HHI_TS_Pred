from thirty import *
import numpy as np
def solve(save=True):
 raw=np.fromfile(work29/'front.f64','<f8').reshape(2,160,81,80).sum(0)
 h=raw[:,:80];h=np.tril(h)+np.swapaxes(np.tril(h,-1),1,2);g=raw[:,80]
 data=[];items=[]
 for n in (1,8,16):
  a=h[:,:n,:n];d=h[:,64:66,:n];x=np.linalg.pinv(a,hermitian=True)
  s=h[:,64:66,64:66]-d@x@d.transpose(0,2,1)
  v=g[:,64:66,None]-d@x@g[:,:n,None];pp=s.sum(0)
  def lift(m):
   m=np.array(m);return ((m@v).transpose(0,2,1)@np.linalg.pinv(m@s@m.T,hermitian=True)@(m@v))[:,0,0]*.5
  z=np.stack([lift(m)for m in ([[1,0]],[[0,1]],[[1,-1]],[[1,1]],np.eye(2))],1)
  assert np.isfinite(z).all()
  res=dict(remove=n,h=pp[0,0],f=pp[1,1],cross=pp[0,1],corr=pp[0,1]/np.sqrt(pp[0,0]*pp[1,1]))
  tag=['H','F','HminusF','HplusF','separate']
  r=z.sum(0)
  data.append(dict(**res,**dict(zip(tag,r)),fraction=100*r[3]/r[4]))
  for k,p in enumerate(s):
   if min(p[0,0],p[1,1])<=1.e-7:continue
   items.append(dict(remove=n,slot=k,h=p[0,0],f=p[1,1],cross=p[0,1],corr=p[0,1]/np.sqrt(p[0,0]*p[1,1]),**dict(zip(tag,z[k]))))
 for key,t in [('cancellation',data),('slot_moments',items)]:
  if save:save30(key,t)
  else:assert tab30(key)==[{k:str(v)for k,v in z.items()}for z in t]
 return data
if __name__=='__main__':
 for z in solve():print(z['remove'],z['corr'],z['fraction'])
