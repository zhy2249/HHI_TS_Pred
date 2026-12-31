from thirtyfour import *
import numpy as np
from screen34 import balanced
def contrast(save=True):
 t=np.fromfile(work34/'train.cells','<f8').reshape(4,512,64,3)
 d=np.fromfile(work34/'select.cells','<f8').reshape(25,4,512,64,3)
 for part,x in zip(('train','select'),(t,d)):
  use=tab34('coordinate_'+part);raw=tab34('contrast_'+part)
  assert all((r['i'],r['digest'],r['payload'])==(s['i'],s['slim'],s['bits'])for r,s in zip(raw,use,strict=True))
  assert sum(int(r['n'])for r in use)==x[...,2].sum()
 deck=[co[r['i']]for r in tab34('coordinate_select')]
 budget=np.array([int(r['bits'])for r in deck])
 rows=[];model=[]
 for lam in (35.,140.,560.):
  facets=[];cost=[];mass=[]
  for k in range(4):
   y=t[k,:,:,0];w=t[k,:,:,1];z=t[k,:,:,2]
   prob=w/np.maximum(w.sum(1)[:,None],1e-14)
   R=np.diag(w.sum(0))-prob.T@w
   g=y.sum(0)-y.sum(1)@prob
   assert abs(g.sum())<1.e-7 and np.max(abs(R.sum(0)))<1.e-7
   b=np.linalg.solve(R+np.eye(64)*lam,g)
   f=b[None,:]-(prob@b)[:,None]
   f[w.sum(1)==0]=0
   for j in range(64):
    model.append(dict(ridge=lam,k=k,code=j,x=j//8-3,y=j%8-3,taps=int(z[:,j].sum()),residual=g[j],logit=b[j]))
   U=d[:,k];gain=(((U[...,0]-.5*U[...,1]*f)*f).sum((1,2))/np.log(2))
   null=(w*f).sum(1);assert np.max(abs(null))<1.e-7
   varied=(z>0).sum(1)>1
   mass.append(U[...,2].sum((1,2)));cost.append(gain)
   facets.append(U[...,2][:,varied,:].sum((1,2)))
  for cfg in ['LB','RA']:
   weight=balanced(deck,budget,cfg)
   for label,ids in [('sig',[0]),('gt1',[1]),('gt2',[2]),('gt3+',[3]),('all',[0,1,2,3])]:
    metric=lambda x:sum(weight@x[k]for k in ids)
    rows.append(dict(ridge=lam,cfg=cfg,stage=label,gain=metric(cost),coverage=100*metric(facets)/metric(mass)))
 for k,v in [('contrast',rows),('directions',model)]:
  if save:save34(k,v)
  assert tab34(k)==[{a:str(b)for a,b in z.items()}for z in v]
 if save:
  for r in rows:
   if r['stage']=='all':print(r)
if __name__=='__main__':contrast()
