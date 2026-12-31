from dataset26 import *
def fetch():
 z=np.fromfile(work26/'influence.bin','<f8')
 A=z[:-3072].reshape(1536,16,16);wt=z[-3072:-1536]
 H=A+np.eye(16)[None,:,:]*(wt[:,None,None]*750+1.e-14)
 origin=np.fromfile(work26/'origin.i16','<i2').reshape(1536,16).astype(float)
 addr=np.fromfile(work26/'wordindex.u16','<u2').astype(int)
 assert len(set(addr))==512 and z[-1536:].sum()==sum(int(i['drawn'])for i in tab26('train_sample'))*12
 return H,origin,addr
def merge(B,o,start,check):
 # Greedy linkage for Euclidean proposals, with exact cluster updates in the second pass
 w=np.bincount(start,B.trace(axis1=1,axis2=2))
 C=np.zeros((512,16));C[start]=o;assert np.array_equal(C[start],o)
 norm=(C*C).sum(1)
 M=(norm[:,None]+norm[None,:]-2*C@C.T)*(w[:,None]*w/(w[:,None]+w))
 M[np.tril_indices(512)]=np.inf
 active=np.ones(512,bool)
 rows=start.copy();out={}
 for r in range(512,min(check)-1,-1):
  if r in check:out[r]=(np.cumsum(active)[rows]-1,C[active].copy())
  if r==min(check):break
  i,j=divmod(M.argmin(),512)
  assert active[i]and active[j]
  active[j]=0;rows[rows==j]=i
  C[i]=(w[i]*C[i]+w[j]*C[j])/(w[i]+w[j]);w[i]+=w[j]
  M[:,j]=M[j,:]=np.inf
  d=((C-C[i])**2).sum(1)*(w[i]*w/(w[i]+w));d[~active]=np.inf
  M[:i,i]=d[:i];M[i,i+1:]=d[i+1:]
 return out
def fit(A,O,idx,count,quant):
 # exact conditional vector equations followed by integer coordinate descent
 H=np.zeros((count,16,16));b=np.zeros((count,16))
 U=np.einsum('ijk,ik->ij',A,O/quant,optimize=True)
 np.add.at(H,idx,A)
 np.add.at(b,idx,U)
 H+=np.eye(16)*1.e-18
 W=np.rint(np.linalg.solve(H,b[:,:,None])[:,:,0]).astype(int)
 for it in range(5):
  for j in range(16):
   e=b[:,j]-(H[:,j]*W).sum(1)
   W[:,j]+=np.rint(e/H[:,j,j]).astype(int)
 W=W.clip(-127,127)
 return W,H,b
def error(A,O,idx,W,quant):
 v=W[idx]*quant-O
 return float(np.einsum('ij,ijk,ik->',v,A,v,optimize=True))
def direct(A,O,idx,count,quant,refine=4):
 idx=idx.copy();W,H,b=fit(A,O,idx,count,quant)
 best=(error(A,O,idx,W,quant),W.copy(),idx.copy())
 hv=A.reshape(1536,-1)
 v0=2*np.einsum('ijl,il->ij',A,O/quant)
 for _ in range(refine):
  dist=hv@(W[:,None,:]*W[:,:,None]).reshape(count,-1).T-v0@W.T
  a=dist.argmin(1)
  # force one previous member per code to prevent dead rows
  price=dist[np.arange(len(idx)),idx]-dist[np.arange(len(idx)),a]
  take=np.lexsort((price,idx));leaders=take[np.r_[True,np.diff(idx[take])!=0]]
  a[leaders]=idx[leaders];assert len(set(a))==count
  if np.array_equal(a,idx):break
  idx=a;W,H,b=fit(A,O,idx,count,quant)
  loss=error(A,O,idx,W,quant)
  if loss<best[0]:best=(loss,W.copy(),idx.copy())
 return best
def groups(rows):
 return [rows.reshape(24,64)[np.r_[:6,6+6*g:12+6*g]]for g in range(3)]
def ranges(W,k):
 F=W[k];return F.min(1).sum(0),F.max(1).sum(0)
def limit(A,O,idx,W,quant,bias):
 W=W.copy();keys=groups(idx);budget=[];n=0
 # adjust along one extreme coordinate, minimizing conditional distortion per resulting decrease
 for g,k in enumerate(keys):
  for j in range(16):
   while True:
    lo,hi=ranges(W[:,j],k)
    if (hi-lo<=255 if bias else (lo>=-128 and hi<=127)):break
    cost=[]
    for sign in (-1,1):
     if not bias and ((sign==-1 and lo>=-128)or(sign==1 and hi<=127)):continue
     for group in k:
      z=W[group,j]*sign
      step=np.unique(group[z==z.max()])
      if z.max()<=0:continue
      affected=np.flatnonzero(np.isin(idx,step));p=idx[affected]
      v=W[p]*quant-O[affected]
      change=quant*(quant*A[affected,j,j]-2*sign*(v*A[affected,j]).sum(1))
      cost.append((change.sum(),sign,step))
    loss,sign,step=min(cost,key=lambda x:x[0]);W[step,j]-=sign;n+=1
    budget.append((g,j,loss));assert n<6000
 # decreasing a positive maximum cannot reduce another group's lower slack unless all that field is positive. Explicit check.
 offsets=[]
 for k in keys:
  lo,hi=ranges(W,k);mid=np.clip(0,hi-127,lo+128)if bias else np.zeros(16,int)
  assert (lo-mid>=-128).all()and (hi-mid<=127).all()
  offsets.append(mid)
 return W,np.array(offsets),n
def code(save=True):
 H,O,addr=fetch()
 results=[];banks=[]
 for count,(seed,centroid)in merge(H,O,addr,[512,384,320,256,192,128]).items():
  for unit in [32,64,16]:
   price,W,idx=direct(H,O,seed,count,unit,4 if count<512 else 0)
   for opt in ([0,1,2] if unit==32 else [0]):
    Z,off,changes=limit(H,O,idx,W,unit,opt==2)if opt else (W,np.zeros((3,16),int),0)
    pairs=[ranges(Z,k)for k in groups(idx)]
    lo=np.stack([a for a,b in pairs]);hi=np.stack([b for a,b in pairs])
    bad=np.count_nonzero((lo-off<-128)|(hi-off>127))
    storage=1536*(1 if count<=256 else 9/8)+16*count+48*(opt==2)
    err=error(H,O,idx,Z,unit)
    results.append(dict(id=len(results),rows=count,unit=unit,mode=opt,edits=changes,bytes=int(storage),unsafe=bad,lo=(lo-off).min(),hi=(hi-off).max(),approx=err,raw=price))
    banks.append((idx.copy(),Z,lo,hi,off,unit))
 if save:
  save26('dictionary',results)
  with (work26/'dict.i16').open('wb')as f:
   for idx,Z,lo,hi,off,unit in banks:
    f.write(np.r_[unit,idx,(Z[idx]*unit).ravel()].astype('<i2').tobytes())
   f.flush();os.fsync(f.fileno())
  for r in results:print(r['id'],r['rows'],r['unit'],r['mode'],r['unsafe'],r['edits'],r['bytes'],round(r['approx'],6))
 return results,banks
if __name__=='__main__':code()
