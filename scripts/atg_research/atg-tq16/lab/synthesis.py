from measures import *
# Full nominal matrices can be replaced by any of the new matrices addressed by a word label.
# Convention: top/bottom and left/right are independent contractions with common tables.
def inputs(i,scope='mts'):
 ar=np.load(cache/f'id{i}.npz')
 for a,x,r,q,z,e,f,p in chunks(i):
  n,h,w=q.shape
  vh=possible(ar,h,w).argmax(1)
  keep=(vh>0 if scope=='mts'else vh==0 if scope=='dct'else vh>=0)
  if not keep.any():continue
  tag=vh[keep];v=tag//10;k=tag%10;V=M(h)[v];H=M(w)[k]
  yield a[keep],x[keep],r[keep],q[keep],z[keep],e[keep],f[keep],v,k,V,H
def labels(a,q):
 n,h,w=q.shape;m=abs(q);cnt=a[:,11];u=m.sum((1,2));lev=m.max((1,2))
 # per axis: common, concentration, extent, neighbors, max level, DC alignment, alternating parities
 c=np.sign(q);g=m.sum(1);oc=(g!=0).sum(1)
 a0=q[:,:,:-1];a1=q[:,:,1:];cross=np.sign(a0)*np.sign(a1)
 t=(cross*np.minimum(abs(a0),abs(a1))).sum((1,2))
 lhs=(g*np.arange(w)).sum(1)
 return np.array([u*0,(cnt*16>h*w).astype(int),np.where(oc==1,0,np.where(lhs*4<u*(w-1),1,2)),1+np.sign(t),np.searchsorted([1,3,8],lev),np.where(g[:,0]*2>=u,0,1),(g[:,1::2].sum(1)&1)*2+(g[:,::2].sum(1)&1),np.searchsorted([6,32],u),np.where(u>cnt,1,0)],'i4')
names=['common','dense','spread','edge','peak','axis','parity','mass','excess']
def moment(i):
 d={}
 for a,X,r,q,z,e,f,v,k,V,H in inputs(i,'all'):
  E=np.stack([X-r,e,f],axis=3).astype(float)
  w=pct(i,1)/len(ids('learn'))/lam(a)
  A=(V.transpose(0,2,1)@z).astype(float)/(2**17)
  D=(z@H).transpose(0,2,1).astype(float)/(2**17)
  for feature,labels0,t,y in [(A,labels(a,q),k,E),(D,labels(a,q.transpose(0,2,1)),v,E.transpose(0,2,1,3))]:
   n=feature.shape[-1];G=feature.transpose(0,2,1)@(w[:,None,None]*np.concatenate([feature,y.reshape(len(y),-1,3*n)],axis=-1))
   for p in np.unique(t):
    if (n,int(p)) not in d:d[n,int(p)]=np.zeros((len(names),4,n,4*n))
    idx=t==p
    u=G[idx].reshape(sum(idx),-1)
    lab=labels0[:,idx]
    for j,b in enumerate(lab):
     sel=np.eye(4)[b]
     d[n,int(p)][j]+=(sel.T@u).reshape(4,n,4*n)
 return d
def make():
 D={}
 with ProcessPoolExecutor(5)as ex:
  for u in ex.map(moment,ids('learn')):
   for key,a in u.items():D[key]=D.get(key,0)+a
 np.savez_compressed(cache/'moment.npz',**{f'm{k}_{p}':x for (k,p),x in D.items()})
def fit(y=(.3,.35,.35),alpha=.2,beta=.65,typ='joint'):
 dest={};ar=np.load(cache/'moment.npz')
 for n in [4,8,16,32]:
  v=M(n).astype(float);arr=np.broadcast_to(v,(len(names),4)+v.shape).copy()
  for p,A in enumerate(v):
   fn=f'm{n}_{p}'
   if fn not in ar:continue
   q=ar[fn];g=q[:,:,:,:n];b=q[:,:,:,n:].reshape(len(names),4,n,n,3)@np.array(y)
   smooth=alpha*(np.trace(g,axis1=-1,axis2=-2)+np.trace(g[0,0])*.1)/n+1.e-10
   delta=np.linalg.solve(g+smooth[:,:,None,None]*np.eye(n),b)
   if typ=='dual':delta=delta
   if typ=='rotate':
    L=A/(64*np.sqrt(n));Ad=delta@L.T;delta=(Ad-Ad.swapaxes(-1,-2))@L*.5
   if typ=='scale':
    L=A/(64*np.sqrt(n));delta=np.diagonal(delta@L.T,axis1=-2,axis2=-1)[:,:,:,None]*L
   arr[:,:,p]+=np.clip(delta*beta,-8,8)
  dest[n]=np.rint(arr).astype('i4')
 return dest
def single(i,model,tag='joint',keep=False):
 vals={};nrow={}
 for a,X,r,q,z,e,f,v,k,V,H in inputs(i,'all'):
  A=labels(a,q);B=labels(a,q.transpose(0,2,1));h,w=r.shape[1:]
  wt=1/lam(a);E=np.stack([X-r,e,f],3)
  for name,j in zip(names,range(len(names))):
   U=model[h][j,B[j],v];W=model[w][j,A[j],k]
   yy=np.clip((U.transpose(0,2,1)@z+64)>>7,-32768,32767)
   yy=np.clip((yy@W+512)>>10,-32768,32767)
   delta=yy-r
   gain=(delta[:,:,:,None]*(2*E-delta[:,:,:,None])).sum((1,2))*wt[:,None]
   affected=np.any(delta!=0,(1,2))
   for mask,scope in [(v==0,'dct'),((v!=0)&(a[:,5]==0),'inter'),((v!=0)&(a[:,5]==1),'intra')]:
    key=scope,name
    vals[key]=vals.get(key,0)+np.r_[gain[mask].sum(0),gain[mask&(a[:,0]==0),1].sum(),affected[mask].sum(),mask.sum()]
 z=[dict(i=i,model=tag,scope=k,name=j,raw=pct(i,v[0]),local=pct(i,v[1]),post=pct(i,v[2]),first=pct(i,v[3]),active=int(v[4]),n=int(v[5]))for (k,j),v in vals.items()]
 return z
strategies={'raw':((1,0,0),.2,.65,'joint'),'mixed':((.3,.35,.35),.2,.65,'joint'),'local':((0,1,0),.2,.65,'joint'),'rot':((.3,.35,.35),.2,.65,'rotate'),'scale':((.3,.35,.35),.2,.65,'scale')}
def trial(i):
 return sum([single(i,fit(*p),name) for name,p in strategies.items()],[])
if __name__=='__main__':
 make()
 with ProcessPoolExecutor(6)as ex:r=sum(ex.map(trial,ids('learn')+ids('select')),[])
 write('synth',r);y=average(r,'synth_mean',['model','scope','name'],['raw','local','post','first'])
 for b in ['learn','select']:
  for k in ['dct','inter','intra']:
   z0=[z for z in y if z['split']==b and z['scope']==k]
   z0.sort(key=lambda t:-min(t['post'],t['local']))
   print(b,k,[(t['name'],t['model'],*[round(t[v],5)for v in ['raw','local','post']])for t in z0[:3]])
