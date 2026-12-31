from base21 import *
labels={'s1':[0,1,2],'s2':[3,4,5,6],'s3':[7,8,9]}
def stats(key,part,tr):
 tag=key+'_'+part
 z=tab21(tag);ref=tab21('mom_'+part)
 assert [(r['i'],r['digest'])for r in z]==[(r['i'],r['digest'])for r in ref]
 n=len(z);m=len(labels[key])
 p=np.fromfile(work21/(tag+'.dyn'),'<f8').reshape(n,m,33,32)
 w=p.sum(0)
 basis=np.fromfile(work21/'tangent.base','<f8',offset=48).reshape(-1,2,48,16,16)
 g=tr[2].reshape(48,16,16)
 for j,idx in enumerate(labels[key]):
  a,b=basis[idx];base=(a*g).sum()
  drive=(b*g).sum(axis=2)
  obs=np.r_[base,drive.sum(axis=0),np.bincount(groups(),weights=drive.sum(1),minlength=15)]
  check=w[j,0]
  assert np.allclose(obs,check,rtol=1.e-9,atol=1.e-6),(idx,base,check[0],max(abs(obs-check)))
 return p
def coef(p,kind,damp=0.,weight=1.):
 a=p.sum(0)
 if kind=='global':X=np.r_[np.ones(16),np.zeros(15)][:,None]
 elif kind=='axis':X=np.eye(31)[:,:16]
 elif kind=='task':X=np.eye(31)[:,16:]
 elif kind=='combined':X=np.eye(31)
 else:raise ValueError(kind)
 L=a[2:,1:]
 g=weight*a[0,1:]-a[1,1:]
 H=X.T@L@X
 J=X.T@g
 t=np.trace(H)/len(H)
 w=np.linalg.solve(H+np.diag((np.diag(H)+.1*t)*damp+1.e-10),J)
 return np.r_[1.,X@w]
def amount(t):
 return (t[1:17][None,:]+t[17:][groups()][:,None])
def measure(p,x):
 v=p[0]@x;w=.5*x@p[1:]@x
 return v-w
def uniform(lam):return np.r_[1.,np.full(16,lam),np.zeros(15)]
def profile(keys,compare=False):
 data=[];scales=[];tr=load('train');sel=load('select') if compare else None
 base=np.fromfile(work21/'tangent.base','<f8',offset=48).reshape(-1,2,48,256)
 for k in keys:
  p=stats(k,'train',tr)
  if compare:q=stats(k,'select',sel)
  for j,idx in enumerate(labels[k]):
   z=p[:,j];t=coef(z,'global')
   name,feature=sources()[idx]
   for mode in ['none','block','global','axis','task','combined']:
    u=uniform(0.)if mode=='none'else uniform(.55)if mode=='block'else t if mode=='global'else coef(z,mode,.12)
    a=amount(u)
    z0=base[idx,0]+base[idx,1]*np.repeat(a,16,axis=1)
    fit=measure(z.sum(0),u)*tr[-1]
    v=dict(name=name,feature=feature,idx=idx,choice=mode,base=t[1],avg=a.mean(),low=a.min(),high=a.max(),projection=fit,local=project_score(tr,z0).sum())
    if compare:v.update(dev=measure(q[:,j].sum(0),u)*sel[-1],dev_old=project_score(sel,z0).sum())
    if mode in ['global','combined']:print(idx,name,feature,mode,*(round(x,5)for x in [a.mean(),a.min(),a.max(),v['projection'],v['local'],v.get('dev',0.)]),flush=True)
    data.append(v);scales.append(dict(idx=idx,choice=mode,**{'l'+str(i):x for i,x in enumerate(u)}))
 if compare:save21('path_fit',data);save21('scales',scales)
 return data
if __name__=='__main__':profile(list(labels)if len(sys.argv)==1 else sys.argv[1:],len(sys.argv)==1)
