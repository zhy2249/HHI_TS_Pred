from twentynine import *
import numpy as np
def fit29(save=True):
 raw=np.fromfile(work29/'front.f64','<f8').reshape(2,160,81,80).sum(0)
 gram=raw[:,:80];gram=np.tril(gram)+np.swapaxes(np.tril(gram,-1),1,2);rhs=raw[:,80]
 diag=gram.diagonal(axis1=1,axis2=2)/np.maximum(gram[:,0,0],1.)[:,None];st=[]
 grp=dict(A=range(16),B=range(16,32),C=range(32,48),D=range(48,64),H=[64],F=[65],T=[66],S=[67],M=[68],O=[69],X=range(70,80))
 net=[];plan=[]
 for ks in ['A','AX','AB','AC','AD','ABC','ABD','ACD','ABCD','AH','AF','AHF','AT','AS','AM','AO','ATSMO','AHFTS','AHFTSMO','ABCDXTSMO','ABCDXHFTSMO']:
  ids=[i for k in ks for i in grp[k]];dim=len(ids);assert len(set(ids))==dim
  d=gram[:,ids][:,:,ids]
  penalty=4.*(diag[:,ids]+1.e-6)+d[:,0,0][:,None]*1.e-5*(diag[:,ids]+1.e-6)
  d[:,range(dim),range(dim)]+=penalty
  x=np.linalg.solve(d,rhs[:,ids,None])[...,0];y=np.zeros((160,80),'<f4');y[:,ids]=x;assert np.isfinite(y).all()
  plan.append(dict(code=ks,case=len(net),d=dim,norm=np.linalg.norm(x)));net.append(y)
 data=np.stack(net).tobytes()
 if save:
  from pack24 import deposit
  save29('front_plan',plan);deposit(work29/'front.f32',data)
 else:assert (work29/'front.f32').read_bytes()==data
 return plan
def analyze(save=True):
 plan=fit29(False);items=[]
 teacher,old={},{}
 for part in ['train','select']:
  teacher.update({t['i']:t for t in tab28('latent_'+part)})
  for z in tab29('front_'+part):
   assert z['teacher']==teacher[z['i']]['digest']
   if z['case']=='-1':old[z['i']]=z
 for z in tab28('packed'):
  if z['label']=='Lite28':
   r=old[z['i']];assert r['digest']==z['digest']and r['integer']==z['payload']and abs(float(r['nominal'])-float(z['cost']))<.001
 for z in tab29('front_select'):
  k=int(z['case']);i=z['i'];v=co[i];b=old[i]
  if k<0:continue
  diff=lambda t:(float(b[t])-float(z[t]))*100/int(v['bits'])
  items.append(dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],code=plan[k]['code'],net=diff('integer'),gross=diff('nominal'),first=diff('first'),later=diff('nominal')-diff('first'),recover=float(z['teacherfit'])*100/int(v['bits'])))
 v=report(items,'net gross first later recover'.split(),['code'])
 for z in v:
  s=[r for r in items if r['code']==z['code']and r['cfg']==z['cfg']]
  z.update(wins=sum(r['net']>0 for r in s),low=min(r['net']for r in s),high=max(r['net']for r in s))
 for k,r in [('front_points',items),('front_summary',v)]:
  if save:save29(k,r)
  else:assert tab29(k)==[{a:str(b)for a,b in z.items()}for z in r]
 return v
if __name__=='__main__':
 if len(sys.argv)==1:fit29()
 else:
  for a,v in by(analyze(),lambda z:z['code']).items():print(a,*[round(z[t],5)for t in ('net','recover')for z in v])
