from pilot import *
def bounds(a):
 # per-state best prefix, original target and all bases
 c,d=a[:,:,:,0],a[:,:,:,1];z=c[:,0]+d[:,0];v=z.min(1)
 best1=(c.min(1)+d[:,0]).min(1);best2=(c[:,0]+d.min(1)).min(1)
 best=(c.min(1)+d.min(1)).min(1);sam=(c+d).min((1,2))
 out=dict(arbitrary=v-best,common=v-sam,carrier=v-best1,payload=v-best2)
 for b in [1,2,4,8]:
  out['cost'+str(b)]=np.maximum(0,v-best-b)
 oc=(c[:,0,None,:]+d).min(2)
 for p in [1,2,4,8]:
  out['motion'+str(p)]=np.maximum(0,v-oc.min(1)-p)
 cand=v[:,None]-oc
 for t in [1,2,4,8,12]:
  qa=cand[:,list(ticks).index(t)]
  out['oracle'+str(t)]=np.maximum(0,qa)
  out['binary'+str(t)]=np.maximum(0,qa-1)
 return out
def go(job):
 i,m=job;p,h=get(i,m);b=int(points()[i-6]['whole_bits']);a=np.load(cache/f'mat{m}{i}.npy')
 g=bounds(a);mi=(a[:,0,:,0]<1e50).sum(1);v0=a[:,0].sum(-1);ex=v0.argmin(1)
 u=np.arange(len(h));ok=(mi==4);c=a[:,:,:,0];d=a[:,:,:,1]
 for j,z in enumerate(masks[:3]):
  f=abs(np.subtract(*cut(v0,z)));g['cheap'+str(j)]=(f<=1).astype(float)
  # best possible recovery if the other label got freely trained rotation, incumbent kept gratis
  other=np.where(z[None,:]!=z[ex,None],c[:,0]+d.min(1),np.inf).min(1)
  g['flip'+str(j)]=np.maximum(0,v0.min(1)-other)
 return dict(i=i,mode=m,num=len(h),allstate=ok.sum(),**{k:100*v.sum()/b if not k.startswith('cheap')else 100*v.mean()for k,v in g.items()})
if __name__=='__main__':
 r=list(map(go,it.product(ids('learn','select'),['fixed','occupied'])))
 save('bound',r)
 for m in ['fixed','occupied']:
  print(m,{k:round(float(np.mean([q[k]for q in r if q['mode']==m])),4)for k in list(r[0])[4:]})
