from origin26 import *
def quant(A,O,idx,n,Q,L):
 H=np.zeros((n,16,16));b=np.zeros((n,16))
 np.add.at(H,idx,A)
 np.add.at(b,idx,np.einsum('ijk,ik->ij',A,O/Q))
 H+=np.eye(16)*1.e-18
 init=np.linalg.solve(H,b[:,:,None])[:,:,0]
 W=L[abs(init[:,:,None]-L).argmin(2)]
 for it in range(5):
  for j in range(16):
   e=b[:,j]-(H[:,j]*W).sum(1)
   target=W[:,j]+e/H[:,j,j]
   W[:,j]=L[abs(target[:,None]-L).argmin(1)]
 return W
def limits(A,O,idx,W,Q,L,center):
 W=W.copy();keys=groups(idx);count=0
 for g,k in enumerate(keys):
  for j in range(16):
   while True:
    lo,hi=ranges(W[:,j],k)
    if (hi-lo<=255 if center else lo>=-128 and hi<=127):break
    proposals=[]
    for sign in [-1,1]:
     if not center and (sign==-1 and lo>=-128 or sign==1 and hi<=127):continue
     for group in k:
      v=W[group,j]*sign;t=v.max()
      if t<=0:continue
      ids=np.unique(group[v==t]);delta=(L*sign)[L*sign<t].max()-t
      ix=np.flatnonzero(np.isin(idx,ids));p=idx[ix]
      err=W[p]*Q-O[ix];d=sign*delta*Q
      penalty=d*(d*A[ix,j,j]+2*(A[ix,j]*err).sum(1))
      proposals.append((penalty.sum()/(-delta),int(delta)*sign,ids))
    score,step,ids=min(proposals,key=lambda x:x[0]);W[ids,j]+=step
    count+=1;assert count<2000
 off=[]
 for k in keys:
  lo,hi=ranges(W,k)
  b=np.clip(0,hi-127,lo+128)if center else np.zeros(16,int)
  assert min(lo-b)>=-128 and max(hi-b)<=127
  off.append(b)
 return W,count,np.array(off)
def improve(A,O,idx,W,n,Q,L):
 # Lloyd step, simultaneous quadratic assignment then conditional quantization
 D=A.reshape(1536,-1)@(W[:,None,:]*W[:,:,None]).reshape(n,-1).T-2*np.einsum('ijl,il->ij',A,O/Q)@W.T
 d=D.argmin(1);penalty=D[np.arange(len(idx)),idx]-D.min(1)
 p=np.lexsort((penalty,idx));a=p[np.r_[True,np.diff(idx[p])!=0]]
 d[a]=idx[a];assert len(set(d))==n
 return d,quant(A,O,d,n,Q,L)
def refine(A,O,idx,W,Q,L):
 # Exact normal equations for one common scalar alphabet, frozen vector labels.
 C=np.searchsorted(L,W);Z=np.eye(16)[C[idx]]
 T=Z.swapaxes(1,2)@A
 M=(T@Z).sum(0)+1.e-19*np.eye(16);rhs=(T@(O/Q)[:,:,None]).sum(0).ravel()
 out=L.copy()
 # Preserve one zero and a strictly ordered integer alphabet.
 for k in range(6):
  for i in range(16):
   if L[i]==0:continue
   want=out[i]+(rhs[i]-M[i]@out)/M[i,i]
   out[i]=max(-32 if i==0 else out[i-1]+1,min(32 if i==15 else out[i+1]-1,round(want)))
 return out
def work(save=True):
 A,O,addr=fetch()
 table=[];bank=[]
 L0=[np.arange(-8,8),np.array([-20,-13,-9,-6,-4,-3,-2,-1,0,1,2,3,4,6,9,13]),np.array([-24,-16,-12,-8,-6,-4,-2,-1,0,1,2,3,4,6,8,12])]
 for n,(seed,c)in merge(A,O,addr,[512,448,384,320,256]).items():
  for it,L in enumerate(L0):
   Q=32;idx=seed.copy();W=quant(A,O,idx,n,Q,L)
   if it:
    for _ in range(3):
     L=refine(A,O,idx,W,Q,L);W=quant(A,O,idx,n,Q,L)
     if n!=512:idx,W=improve(A,O,idx,W,n,Q,L)
   for adjust in ([False,True]if it else [False]):
    Z,num,off=limits(A,O,idx,W,Q,L,adjust)
    costs=error(A,O,idx,Z,Q)
    s=1536*(1 if n<=256 else 9/8)+8*n+(16 if it else 0)+(48 if adjust else 0)
    code=np.searchsorted(L,Z)
    assert np.all(L[code]==Z)and len(set(L))==16 and np.all(np.abs(off)<128)
    table.append(dict(id=len(bank),rows=n,init=it,offset=int(adjust),bytes=int(s),loss=costs,edits=num,unique=len(np.unique(code,axis=0)),alphabet=' '.join(map(str,L))))
    bank.append((idx,Z,Q,off,L,code))
 if save:
  save26('palette',table)
  with (work26/'palette.i16').open('wb')as f:
   for ix,W,Q,off,L,c in bank:
    f.write(np.r_[Q,ix,(W[ix]*Q).ravel()].astype('<i2').tobytes())
   f.flush();os.fsync(f.fileno())
  for v in table:print(v['id'],v['rows'],v['bytes'],v['edits'],round(v['loss'],5),v['alphabet']if not v['offset']and v['init']else'')
 return table,bank
if __name__=='__main__':work()
