from recover import *
# one projection per coded slot, four phase-dependent two-dimensional synthesis maps
def embed(mat,t):return mat[t] if mat.ndim==3 else mat
def stage(i,kind,code,save=True):
 z=[]
 for s in observations(i,kind):
  a,X=s[:2];n,h,w=X.shape
  bankpair=menu(w,h)if kind else np.array([[oldpair(t,w,h)for t in range(4)]])
  typ=np.unique(bankpair)
  for tag in typ:
   v=feature(s,int(tag),code=code)
   z.append(v.astype('f4'))
 # size 120 MB per worst file. Cache instead of recomputing on each analysis.
 if save:np.save(cache/f'fv{i}_{kind}_{code}.npy',np.concatenate(z))
def rawtable(i,b,code=0):
 file=cache/f'fv{i}_{b}_{code}.npy'
 if not file.exists():stage(i,b,code)
 arr=np.load(file,mmap_mode='r');start=0
 for s in observations(i,b):
  n,h,w=s[1].shape
  table=menu(w,h)if b else np.array([[oldpair(t,w,h)for t in range(4)]])
  tags=np.unique(table);j=start+len(tags)*n
  vals=arr[start:j].reshape(len(tags),n,4,9);start=j
  yield s,table,dict(zip(tags,vals))
 assert start==len(arr)
def emit(i,b,code):
 # mode prices, using a single optimally selected word from each terminal class.
 tracks=[]
 for s,table,bank0 in rawtable(i,b,code):
  a,X,r,q,z,e,f,p,pair,j=s;n,h,w=X.shape
  t=a[:,7]-5;known=t>=0
  good=~known[:,None]|(table[:,t].T==pair[:,None])
  assert good.any(1).all()
  # Export each block with the measured tag that won historically. For DCT blocks don't assume a missing MTS orientation.
  vox=[];tags=[]
  for u,fv in bank0.items():
   mask=(pair==u)
   if not mask.any():continue
   ys=fv[mask].astype(float);aa=a[mask];me=aa[:,7]-5;ii=np.arange(len(me))
   tag0=flags(aa,ys[:,:,7],ys[:,:,8])[:,:,1]
   tail=np.where(b,np.where(ys[:,:,7]<=6,0,np.where((ys[:,:,7]>32)&(me[:,None]>=2),3,2)),2)
   ok=np.where(b,np.where(ys[:,:,7]<=6,me[:,None]==0,np.where(ys[:,:,7]<=32,me[:,None]<4,True)),True)
   y=vectors(ys,tag0+tail+np.where(ok,0.,1e15),0)
   tags.append(np.flatnonzero(mask));vox.append(y)
  if vox:tracks.append(np.concatenate(vox)[np.concatenate(tags).argsort()])
 return np.concatenate(tracks)
if __name__=='__main__':
 tasks=[(i,b,0)for i in ids('learn')+ids('select')for b in [0,1]]
 def task(t):stage(*t);return t
 with ProcessPoolExecutor(6)as ex:print(list(ex.map(task,tasks)))
