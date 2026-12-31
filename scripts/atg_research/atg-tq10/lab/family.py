from pilot import *
from concurrent.futures import ProcessPoolExecutor
# 4 rotations: r0 r1 on carriers, t0 t1 on target; 0=unmoved. mode -1: identity
def family():
 yield (-1,0,0,0,0)
 for mask in (-1,0,1,2):
  for v in [1,2,4,8,12,16,24,32]:
   for sign in [1,-1]:
    k=sign*v
    if mask==-1:
     for a,b in ((0,k),(k,0),(k,k),(k,-k)):yield (-1,a,a,b,b)
    else:
     for a,b in ((k,0),(0,k),(k,-k),(0,0)):
      for c,d in ((k,0),(0,k),(k,-k),(0,0)):
       if a==b==c==d==0:continue
       yield (mask,a,b,c,d)
G=list(family());lookup={v:i for i,v in enumerate(ticks)}
def groups(h):
 intra=h[:,4].astype(int);shape=(h[:,5]>h[:,6])+2*(h[:,5]<h[:,6]);long=h[:,2]==6
 return intra+2*long+4*shape+12*(h[:,10]>=12)
def cost(a,ix):
 m,a0,a1,b0,b1=G[ix]
 if m<0:mask=np.zeros(4,'i4')
 else:mask=masks[m]
 j=np.arange(4)
 return a[:,np.where(mask,lookup[a1],lookup[a0]),j,0]+a[:,np.where(mask,lookup[b1],lookup[b0]),j,1]
def calc(job):
 i,mode=job;p,h=get(i,mode);a=np.load(cache/f'mat{mode}{i}.npy')
 group=groups(h);c=100/int(points()[i-6]['whole_bits'])
 zero=cost(a,0);v=zero.min(1);stats=[];sizes=np.bincount(group,minlength=24)
 mask=np.where(sizes>0)[0]
 f0=[]
 for m in range(3):
  x,y=cut(zero,masks[m]);f0.append(np.maximum(0,1-(np.maximum(x,y)-v)))
 for ix,f in enumerate(G):
  j=cost(a,ix);low=j.min(1);g=v-low
  l=[]
  for m in ([f[0]]if f[0]>=0 else range(3)):
   x,y=cut(j,masks[m]);loss=np.maximum(x,y)-v
   free=1-loss.clip(0,1)
   l.append([np.bincount(group,q,minlength=24)for q in (g,free-f0[m],free,(abs(x-y)<1).astype(float),(loss<=1).astype(float))])
  stats.append(np.mean(l,0)*c)
 q=np.stack(stats)
 np.savez(cache/f'fam{mode}{i}.npz',val=q,counts=sizes)
def training(mode,tag):
 u=[];counts=[]
 for i in ids(tag):
  with np.load(cache/f'fam{mode}{i}.npz')as z:u.append(z['val']);counts.append(z['counts'])
 return np.stack(u),np.stack(counts)
def choose(t,N):
 ci=np.arange(24);g=t[:,0,:];f=t[:,1,:]
 eligible=N>=150
 mask=np.array([q[0]<0 for q in G])
 simple=np.array([(a==b)for _,a,b,x,y in G])
 for name,s in [('R',g),('F',f),('relative',t[:,3,:]),('J',g+f),('budget',np.where(g>=-0.0002,f,-np.inf)),('slow',np.where(mask,g.T,-np.inf).T),('noCarrier',np.where(simple,(g+f).T,-np.inf).T)]:
  yield name,np.where(eligible,s.argmax(0),0)
def collect():
 save('family',[dict(idx=i,mask=m,a0=a,a1=b,b0=c,b1=d)for i,(m,a,b,c,d)in enumerate(G)])
 ls=[];params=[]
 for mode in ['fixed','occupied']:
  learn,n=training(mode,'learn');sel,n2=training(mode,'select');t=learn.mean(0)
  for name,px in choose(t,n.sum(0)):
   for g,ix in enumerate(px):params.append(dict(mode=mode,objective=name,cell=g,id=ix,train=n[:,g].sum(),info=t[ix,1,g],gain=t[ix,0,g]))
   for tag,v in [('learn',t),('select',sel.mean(0))]:
    y=v[px,:,np.arange(24)].sum(0)
    ls.append(dict(mode=mode,method=name,set=tag,N=(px!=0).sum(),gain=y[0],F=y[1],absolute=y[2],relative=y[3],both=y[4]))
    print(mode,name,tag,(px!=0).sum(),np.round(y[:2],6))
 save('policies',params);save('policystats',ls)
if __name__=='__main__':
 with ProcessPoolExecutor(5)as w:list(w.map(calc,it.product(ids('learn','select'),['fixed','occupied'])))
 collect()
