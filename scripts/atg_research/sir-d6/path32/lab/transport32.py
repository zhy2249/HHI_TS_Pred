from hold32 import *
from pack24 import deposit
import numpy as np
def project(save=True):
 src=np.fromfile(work32/'transport.f64','<f8').reshape(2,3,10,65,64).sum(0)
 H=src[:,:,:64]
 H=np.tril(H)+np.tril(H,-1).swapaxes(-1,-2)
 b=src[:,:,64]
 sets=dict(B=[0,56,57],P=range(1,8),D=range(8,12),E=range(12,16),L=range(16,32),R=range(32,48),F=range(48,52),G=range(52,56),K=range(58,60),U=range(60,64))
 items=[];data=[]
 for keys in ('B','BP','BPD','BPDE','BR','BL','BF','BG','BLR','BLRF','BLRFGK','BPDELR','BPDELRFGK','BPDELRFGKU','BPDELFK','BLFK','BPDLFK'):
  v=[x for j in keys for x in sets[j]]
  a=H[:,:,v][:,:,:,v];l=len(v);d=a.diagonal(axis1=2,axis2=3).copy();a[:,:,range(l),range(l)]+=2+0.00015*d+np.minimum(10,8*d/np.maximum(1,d[:,:,:1]))
  theta=np.linalg.solve(a,b[:,:,v,None])[...,0];assert np.isfinite(theta).all()
  z=np.zeros_like(b);z[:,:,v]=theta
  data.append(z*4096/np.log(2));items.append(dict(id=len(items),code=keys,features=l,rms=np.mean(theta**2)**.5))
 buf=np.asarray(data,'<f4').tobytes()
 if save:save32('transport_plan',items);deposit(work32/'transport.f32',buf)
 else:assert buf==(work32/'transport.f32').read_bytes()
 return items
def evaluate(save=True):
 plan=project(False)
 src=tab32('transport_select');prior=['Current','Slim30','Joint24']
 t={v['i']:v['digest']for v in tab28('latent_select')};ref={(z['i'],z['base']):z for z in tab32('hold')if z['online']=='0'}
 out=[]
 for q in src:
  i=q['i'];p=prior[int(q['prior'])];j=int(q['id']);r=ref[i,p]
  assert t[i]==q['teacher'];a=co[i]
  if j<0:
   assert all(q[z]==r[z]for z in ['digest','payload']);continue
  s=100/int(a['bits'])
  out.append(dict(i=i,seq=a['seq'],qp=a['qp'],cfg=a['cfg'],base=p,code=plan[j]['code'],increment=(int(r['payload'])-int(q['payload']))*s,nominal=(float(r['nominal'])-float(q['nominal']))*s))
 return group32(out,'transport_points','increment nominal'.split(),['base','code'],'transport_summary',save)
if __name__=='__main__':
 if len(sys.argv)==1:project()
 else:
  summary=evaluate()
  for k,g in by(summary,lambda r:r['base']).items():
   for label,a in by(g,lambda r:r['code']).items():print(k,label,*[round(s['increment'],5)for s in a],*[s['win']for s in a])

