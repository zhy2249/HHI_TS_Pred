from price import *
# split indices of the 4 states, modulo exchange of labels
masks=np.array([[j>>k&1 for k in range(4)]for j in [6,10,12,2,4,8,14]],'i4')
def cut(x,h):
 a,b=np.where(h==0)[0],np.where(h==1)[0]
 return np.minimum.reduce([x[...,j]for j in a]),np.minimum.reduce([x[...,j]for j in b])
def value(a,h,tau=1):
 q=a[:,:,:,0]+a[:,0:1,:,1];x,y=cut(q,h);e=q[:,0].min(1,keepdims=True)
 g=e-np.minimum(x,y)
 f=(tau-np.maximum(0,np.maximum(x,y)-e)).clip(0)
 loose=(tau-abs(x-y)).clip(0)
 k=(abs(x-y)<=tau)
 return g,f,loose,k
def pilot(z):
 i,m=z;b=int(points()[i-6]['whole_bits']);p,h=get(i,m);a=np.load(cache/f'mat{m}{i}.npy')
 v=[];units=len(h)
 for lab in range(3):
  g,f,l,k=value(a,masks[lab]);E=a[:,0].sum(-1).min(1)
  for g1 in [0,1]:
   mask=h[:,4]==g1;mass=mask.sum()
   if not mass:continue
   for t,theta in enumerate(ticks):
    q=E-(a[:,0,:,0]+a[:,t,:,1]).min(1)
    r=E-(a[:,t,:,0]+a[:,t,:,1]).min(1)
    scale=100/b;s=lambda val:scale*val[mask].sum()
    v.append(dict(i=i,mode=m,lab=lab,intra=g1,theta=theta,tu=mass,reachable=int(np.sum((a[mask,0,:,0]<1e50).sum(1)==4)),rd=s(g[:,t]),target=s(q),both=s(r),freedom=s(f[:,t]),flexible=s(l[:,t]),free_pct=100*k[mask,t].mean(),extra=s(f[:,t]-f[:,0])))
 return v
if __name__=='__main__':
 with ProcessPoolExecutor(4)as f:z=sum(f.map(pilot,it.product(ids('learn','select'),['fixed','occupied'])),[])
 save('pilot',z)
 for mode in ['fixed','occupied']:
  for intra in [0,1]:
   y=[q for q in z if q['i']in ids('learn') and q['mode']==mode and q['lab']==0 and q['intra']==intra]
   print(mode,intra,'old P',round(np.mean([t['free_pct']for t in y if not t['theta']]),3))
   for name in ['rd','target','extra','flexible']:
    a=[np.mean([t[name]for t in y if t['theta']==v])for v in ticks]
    print(name,np.round(a[:9],5),ticks[np.argmax(a)])
