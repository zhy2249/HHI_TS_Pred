"""Generate coupled nonseparable basis, integer synthesis with signed lattice-conditioned tables."""
from variants import *
from synthesis import inputs
def phase(q):
 w,h=q.shape[-1],q.shape[-2]
 z=q.reshape(*q.shape[:-2],h*w)[...,scan(w,h)]&1
 return z[...,0::2].sum(-1)%2+2*(z[...,1::2].sum(-1)%2)
def frame(a,q,b):
 return np.stack([np.zeros(len(a),int),phase(q),np.searchsorted([2,5,16],abs(q).sum((1,2))),np.searchsorted([1,2,5],abs(q).max((1,2))),np.searchsorted([2,4,9],a[:,11]),np.minimum(3,np.log2(a[:,1]*a[:,2]).astype(int)-4)],0)
types=['pooled','phase','mass','peak','nnz','size']
def moments(i):
 # Normalized coefficient planes for the sixteen lowest rectangular atoms.
 G=np.zeros((2,len(types),4,3,16,16))
 for a,X,r,q,z,e,f,v,k,V,H in inputs(i):
  W,H0=a[0,1:3];S=(W*H0)**.5
  # derivative of the continuous contraction (r integer is the center)
  cost=pct(i,1)/len(ids('learn'))/lam(a)
  X0=np.stack([X-r,e,f],1).astype(float)
  y=z[:,:4,:4].reshape(-1,16)*(S/32.)
  target=(V[:,None,:4,:]@X0@H[:,None,:4].transpose(0,1,3,2)).reshape(-1,3,16)/(4096*S)
  val=y[:,None,:]+target
  g=(val[:,:,:,None]*y[:,None,None,:])*cost[:,None,None,None]
  f0=frame(a,q,0)
  for b in (0,1):
   keep=a[:,5]==b
   if not keep.any():continue
   l=g[keep].reshape(sum(keep),-1)
   for j,v0 in enumerate(f0):
    G[b,j]+=(np.eye(4)[v0[keep]].T@l).reshape(4,3,16,16)
 return G
def fit(G,mask=0,scale=1,stage=0):
 # Ridge, shrinkage weighted relative to total energy. Three observations were formed on the same block.
 a=G.sum(0) if G.ndim==7 else G
 y=([.2,.45,.35] if stage==0 else [1,0,0])
 B=(a*np.array(y)[None,None,None,:,None,None]).sum(3)
 C=(B-B.swapaxes(-2,-1))/2
 H=B-C
 tr=np.trace(H,axis1=-2,axis2=-1)
 ridge=np.maximum(tr+tr.sum(2,keepdims=True)*.02,.0001)/16
 # parallel plane bases use at most 4 disjoint rotations; full option is the orthogonal Procrustes fit
 if mask==0:
  return np.rint(4096*polar(H+scale*C+.1*ridge[:,:,:,None,None]*np.eye(16))).astype('i4')
 A=np.zeros_like(B)+np.eye(16)
 for k in np.ndindex(B.shape[:3]):
  weights=[]
  for x in range(16):
   for y0 in range(x):
    angle=np.arctan2(2*C[k][x,y0]*scale,H[k][x,x]+H[k][y0,y0]+.2*ridge[k])
    gain=2*C[k][x,y0]*np.sin(angle)*scale+(H[k][x,x]+H[k][y0,y0]+.2*ridge[k])*(np.cos(angle)-1)
    weights.append((gain,x,y0,angle))
  busy=set()
  for gain,x,y0,angle in sorted(weights,reverse=True):
   if x in busy or y0 in busy:continue
   if len(busy)==2*mask:break
   busy.update([x,y0])
   A[k][x,x]=A[k][y0,y0]=np.cos(angle)
   A[k][x,y0]=np.sin(angle);A[k][y0,x]=-np.sin(angle)
 return np.rint(4096*A).astype('i4')
def twist(z,R):
 t=z.copy();x=z[:,:4,:4].reshape(-1,16)
 v=(R.astype('i8')@x[:,:,None])[:,:,0]
 t[:,:4,:4]=(np.sign(v)*((abs(v)+2048)//4096)).reshape(-1,4,4).clip(-32768,32767)
 return t
def run(i):
 G=np.load(cache/'pro.npy')
 d={}
 for a,X,r,q,z,e,f,v,k,V,H in inputs(i):
  wgt=pct(i,1)/lam(a);I=a[:,5]
  E=np.stack([X-r,e,f],3)
  for j,label0 in enumerate(frame(a,q,0)):
   for layer,AA in enumerate(G):
    R=AA[I,j,label0]
    Z=twist(z,R);yy=np.clip((V.transpose(0,2,1)@Z+64)>>7,-32768,32767)
    yy=np.clip((yy@H+512)>>10,-32768,32767);delta=yy-r
    gain=(delta[:,:,:,None]*(2*E-delta[:,:,:,None])).sum((1,2))*wgt[:,None]
    for b in (0,1):
     key=(j,layer,b);idx=I==b
     d[key]=d.get(key,0)+np.r_[gain[idx].sum(0),np.any(delta[idx]!=0,(1,2)).sum(),np.any(Z[idx]!=z[idx],(1,2)).sum()]
 return [dict(i=i,name=types[j],variant=layer,b=b,raw=a[0],local=a[1],post=a[2],changed=a[3],signals=a[4])for (j,layer,b),a in d.items()]
if __name__=='__main__':
 with ProcessPoolExecutor(6)as ex:
  G=np.stack(list(ex.map(moments,ids('learn'))))
  A=np.stack([fit(G,*z)for z in [(0,1,0),(0,.5,0),(4,1,0),(4,.5,0),(0,1,1)]])
  np.save(cache/'pro.npy',A)
  z=sum(ex.map(run,ids('learn')+ids('select')),[])
 write('fixed',z);r=average(z,'fixed_mean',['name','variant','b'],['raw','local','post','changed','signals'])
 for g in ['learn','select']:
  for b in [0,1]:
   v=[t for t in r if t['b']==b and t['split']==g]
   for t in sorted(v,key=lambda t:-min(t['local'],t['post']))[:3]:print(g,b,t['name'],t['variant'],np.round([t[k]for k in ['raw','local','post']],6))
