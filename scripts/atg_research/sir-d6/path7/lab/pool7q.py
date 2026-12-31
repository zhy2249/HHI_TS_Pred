from seven import *
import numpy as np
L=49;D=147;rank=16
types=['presence','truth','surprise','all']
ranks=[1,2,4,8,12,16]
def dump(file,z):
 with (w7/file).open('wb')as f:
  z.tofile(f);f.flush();os.fsync(f.fileno())
def find_basis():
 x=np.memmap(w7/'gram7.raw',dtype='f8',mode='r',shape=(9,L,D+1,D))[3:5].copy()
 v=x[:,:,:D,:].reshape(-1,D,D);h=v+v.transpose(0,2,1);h[:,np.arange(D),np.arange(D)]*=.5
 b=h+48*np.eye(D)
 g=x[:,:,D,:].reshape(-1,D)
 controls=[]
 rows=[]
 for t,which in enumerate([[0],[0,1],[0,2],[0,1,2]]):
  iv=np.concatenate([np.arange(j*L,j*L+L)for j in which])
  A=b[:,iv][:,:,iv].mean(0)
  C=np.linalg.cholesky(A)
  P=np.linalg.solve(C,g[:,iv].T).T
  _,s,vt=np.linalg.svd(P,full_matrices=False)
  U=np.linalg.solve(C.T,vt[:rank].T)
  R=np.zeros((D,rank),np.int8)
  R[iv]=np.rint(127*U/np.max(np.abs(U),axis=0)).astype(np.int8)
  for k in ranks:rows.append(dict(type=types[t],k=k,fraction=(s[:k]**2).sum()/(s**2).sum(),params=(len(iv)+2*L)*k))
  controls.append(R)
 dump('basis7.s8',np.asarray(controls,np.int8));save7('pooled_basis',rows)
def solve():
 x=np.fromfile(w7/'mom7.raw',dtype=np.float64).reshape(4,L,2*rank+1,rank*2)
 out=[];rows=[];shifts=[]
 for f in range(4):
  v=x[f,:,:2*rank];h=v+v.transpose(0,2,1);h[:,np.arange(32),np.arange(32)]*=.5
  g=x[f,:,2*rank]
  assert np.allclose(h,h.transpose(0,2,1))
  for k in ranks:
   for a in range(4):
    M=np.eye(32)[:,:k];N=np.eye(32)[:,16:16+k]
    T=[M,N,M+N,np.concatenate([M,N],axis=1)][a]
    J=T.T@h@T
    # Ridge in units of each coordinate's aggregate rms, shared across targets.
    norm=np.maximum(1.,np.diagonal(J.mean(0))/(np.trace(h.mean(0))*.0001))
    b=np.linalg.solve(J+np.diag(8*norm),(g@T)[...,None])[:,:,0]@T.T
    C=b*(16/np.log(2))
    if a==2:assert np.array_equal(C[:,:16],C[:,16:])
    best=np.full(L,np.inf);W=np.zeros_like(C,dtype=np.int8);shift=np.zeros(L,np.uint8)
    for j in range(4,16):
     trial=np.rint(np.clip(C*(2**j),-127,127)).astype(np.int8)
     err=trial.astype(float)/(2**j)-C
     energy=(err[:,:,None]*h*err[:,None,:]).sum((1,2))
     choose=energy<best
     best[choose]=energy[choose];W[choose]=trial[choose];shift[choose]=j
    shifts.append(shift)
    out.append(W)
    rows.append(dict(i=len(rows),type=types[f],k=k,view=['west','north','add','both'][a],clamped=np.sum(abs(W)==127),total=(k*L*(2 if a==3 else 1))))
 dump('out7q.s8',np.asarray(out));dump('out7q.u8',np.asarray(shifts));save7('pooled_headsq',rows)
if __name__=='__main__':find_basis()if len(sys.argv)==1 else solve()
