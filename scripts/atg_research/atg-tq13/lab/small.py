from stream import *
import sys
def token(namma,R,A):
 if namma=='none':return R['std']
 return R[namma]
names=['none','T','C','sym','prev3','tri']
def extract(i):
 t,A,u,first,R,h,w=arrays(i)
 j,n,s,y,d,e,sg=A.T
 keep=n<=8
 q=n-1+8*(first+2*t[u,5]);q=q[keep];y=y[keep];a=h[u][keep];b=w[u][keep];D=d[keep];E=e[keep]
 # Prices in percent normalized by full prior frame-set bits.
 test=np.arange(-8,9)
 def levels(m):
  return np.clip(y+np.sign(m)*np.floor(abs(m)*a/64+.5),1,32767)-y
 tags=np.stack([(q*16+token(name,R,A)[keep])for name in names])
 rates=np.empty((len(names),512,17,2))
 for k,m in enumerate(test):
  z=levels(m);x=z*(2*D-z)*b;v=z*(2*E-z)*b
  for l,g in enumerate(tags):rates[l,:,k,:]=np.array([np.bincount(g,x,minlength=512),np.bincount(g,v,minlength=512)]).T
 # Released state plus arbitrary dependence on rounded step size. Continuous L2 optimum per cell and exact integer upper.
 x=tags[-1]*256+np.rint(2*a).astype(int) # use unique inverse step, not a compact numeric collision
 _,ix=np.unique(np.c_[tags[-1],a],axis=0,return_inverse=True);ix=ix.ravel()
 r,p,v=[np.bincount(ix,z) for z in (b,b*D,b*E)]
 cheap=np.minimum(p**2/r,v**2/r)*(p*v>0)
 opt=np.maximum(np.floor(p/r),-32768)
 opt1=np.maximum(np.floor(v/r),-32768)
 ca=p**2/r;cb=v**2/r
 return rates,dict(i=i,all=len(n),used=len(q),localMean=ca.sum(),postMean=cb.sum(),both=cheap.sum(),cells=len(r),integer=np.maximum(opt*(2*p-r*opt),(opt+1)*(2*p-r*(opt+1))).sum(),integerFinal=np.maximum(opt1*(2*v-r*opt1),(opt1+1)*(2*v-r*(opt1+1))).sum())
def train(x):
 # stabilize ties: smaller abs, then negative
 order=sorted(range(17),key=lambda j:(abs(j-8),j))
 return np.array(order)[x[:,:,order,:].min(-1).argmax(2)]
def details(i):
 t,A,u,first,R,h,w=arrays(i)
 j,n,s,y,d,e,sg=A.T;keep=n<=8;h0=h[u];w0=w[u]
 out1=[]
 for name in names:
  z=np.load(data/'centers.npz')['rules'][names.index(name)]
  tag=np.minimum(n-1,7)+8*(first+2*t[u,5])
  delta=z[(tag*16+token(name,R,A))]*keep
  adj=np.clip(y+np.sign(delta)*np.floor(abs(delta)*h0/64+.5),1,32767)-y
  for group,mask in [('all',j>=0),('first',t[u,0]==0),('later',t[u,0]>0),('intra',t[u,5]==1),('inter',t[u,5]==0),('one',n==1),('two',n==2),('entry',first),('body',~first)]:
   out1.append(dict(i=i,rule=name,part=group,n=int(mask.sum()),operated=int((mask&(adj!=0)).sum()),local0=np.sum(mask*w0*adj*(2*d-adj)),post0=np.sum(mask*w0*adj*(2*e-adj))))
 return out1
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:A=list(ex.map(extract,ids()))
 X=np.stack([r[0]for r in A]);write('celllimit',[r[1]for r in A])
 tr=train(X[np.array(ids('learn'))-6].mean(0))
 np.savez_compressed(data/'centers.npz',rules=(tr-8).astype('i1'))
 r=[]
 for k,i in enumerate(ids()):
  q=point(i);alt=train(X[[j for j,u in enumerate(src())if u['title']!=q['title']]].mean(0))
  for j,name in enumerate(names):
   v=X[k,j]
   for mode,y in [('learn',tr[j]),('hold',alt[j]),('oracle',train(X[k])[j])]:
    val=v[np.arange(len(y)),y,:].sum(0)
    r.append(dict(i=i,tag=name,mode=mode,local0=val[0],post0=val[1],active=np.sum(y!=8),bound=v[:,:,0].max(1).sum(),upper=v[:,:,1].max(1).sum()))
 write('small',r);c=average(r,'small_mean',['tag','mode'],['local0','post0','active','bound','upper'])
 with ProcessPoolExecutor(3)as ex:z=sum(ex.map(details,ids()),[])
 write('small_points',z)
 for a,b in zip([a for a in r if a['mode']=='learn'],[q for q in z if q['part']=='all']):
  assert a['tag']==b['rule'] and a['i']==b['i']
  assert abs(a['local0']-b['local0'])<1e-7 and abs(a['post0']-b['post0'])<1e-7
 for v in c:
  if v['split']in ('LB8','LB21','L26','RA5')and v['mode'] in ('hold','learn') and v['tag']in ('none','tri','T','prev3'):
   print(v['split'],v['mode'],v['tag'],np.round([v['local0'],v['post0'],v['bound'],v['active']],5))
