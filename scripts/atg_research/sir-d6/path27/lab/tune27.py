from correct27 import *
from refine27 import controls
def run_bank(A,B,label,S,seed,alpha,bits,loops=4):
 # The trajectories of all repeated occurrences of a shared row enter the same normal equation.
 X=old()[1];XT=to_matrix(expand(X))
 K=len(seed);T=seed.copy();hot=np.eye(16)[S]
 f=np.zeros((384,80,64))
 for k in range(4):f[:,16*(k+1):16*(k+2),16*k:16*(k+1)]=hot
 def reduce(a):
  r=np.zeros((K,*a.shape[1:]));np.add.at(r,label,a);return r
 M=reduce(f.transpose(0,2,1)@A@f);P=A[:,:16,:16];C=XT[:,:16].astype(int)
 truth=alpha*B*.5
 target=(A@XT[:,:,None])[:,:,0]+truth
 def zscore():
  z=delta(V,X);return total(A,z)-alpha*(B*z).sum(1)
 def upd():
  W=T[label[:,None],S].copy();W[:,:,0]=C;return W
 def pack():
  return T[:,:,1:].transpose(0,2,1).reshape(K,64)
 V=upd();ridx=label if bits==4 else np.repeat(label[:,None],16,1)
 if bits<4:
  H=A.copy()
  need=XT+np.linalg.solve(A,truth[:,:,None])[:,:,0]
  W=controls(H,need,to_matrix(expand(V)),ridx,1<<bits)
  L=(abs(C[:,:,None]-W[label,None,:])).argmin(-1)
  C=W[ridx,L];V=upd()
 else:W=np.zeros((K,1),int);L=C+7
 def adjustread():
  nonlocal C,L,W,V
  if bits==4:
   Z=to_matrix(expand(V))
   for j in range(16):
    rr=target[:,j]-(A[:,j]*Z).sum(1)+P[:,j,j]*C[:,j]
    C[:,j]=np.rint(rr/P[:,j,j]).clip(-7,7);Z[:,j]=C[:,j]
   L=C+7
  else:
   Z=to_matrix(expand(V))
   for j in range(16):
    rr=(A[:,j]*Z).sum(1)-target[:,j]
    e=W[label]-C[:,j,None];z=e*(2*rr[:,None]+P[:,j,j,None]*e)
    L[:,j]=z.argmin(1);C[:,j]=W[label,L[:,j]];Z[:,j]=C[:,j]
   G=np.eye(1<<bits)[L]
   Z[:,:16]=0
   Q=reduce(G.transpose(0,2,1)@P@G)
   y0=target[:,:16]-(A[:,:16]@Z[:,:,None])[:,:,0]
   U=reduce((G.transpose(0,2,1)@y0[:,:,None])[:,:,0])
   for j in range(1<<bits):
    h=Q[:,j,j];m=h>0
    W[m,j]=np.rint(W[m,j]+(U[m,j]-(Q[m,j]*W[m]).sum(1))/h[m]).clip(-7,7)
   C=W[ridx,L]
  V=upd()
 def adjustwrite():
  nonlocal V,T
  buf=np.zeros_like(XT);buf[:,:16]=C
  Y=reduce((f.transpose(0,2,1)@(target-(A@buf[:,:,None])[:,:,0])[:,:,None])[:,:,0])
  Z=expand(T)[:,:,1:].transpose(0,2,1).reshape(K,64).copy()
  for i in range(16):
   k=np.arange(4)*16+i
   Q=M[:,k[:,None],k[None,:]];r=Y[:,k]-(M[:,k]@Z[:,:,None])[:,:,0]+(Q@Z[:,k,None])[:,:,0]
   HH=np.zeros((K,5,5));g=np.zeros((K,5))
   HH[:,1:,1:]=Q;g[:,1:]=r
   on=Q.trace(axis1=1,axis2=2)>0
   T[on,i]=snap(HH[on],g[on],T[on,i].copy(),False)
   Z[:,k]=expand(T[:,i])[:,1:]
  V=upd()
 prev=zscore().sum()
 for _ in range(loops):
  adjustread();adjustwrite()
  now=zscore().sum()
  assert now<=prev+1.e-10,(now,prev)
  prev=now
 assert np.array_equal(upd(),V)
 return V,T,W,L
def solvebank(save=True):
 base=np.load(work27/'joint.npz');x=old()[1]
 rec=[dict(model=0,method='original',K=16,bytes=10112,desc='0')];values=[x]
 codes={}
 for id in (3,4,5,6):
  bank,label,S,r=[base[f'{id}_{j}'].astype(int)for j in range(4)]
  K=len(bank)
  for bits in (4,3):
   for alpha,mode in [(0,0),(.65,0),(1,0),(.65,1)]:
    H,G=objective(mode,.045)
    new,T,W,L=run_bank(H,G,label,S,bank,alpha,bits,3)
    i=len(rec);values.append(new)
    b=3072+384*(K-1).bit_length()//8+K*64+bits*768+(K*4 if bits==3 else 0)
    rec.append(dict(model=i,method=f'd{bits}',K=K,bytes=b,desc=f'{mode}_{alpha}'))
    for k,v in enumerate([T,label,S,W,L]):codes[str(i)+'_'+str(k)]=v.astype('<i2')
    if save:print(i,bits,K,alpha,mode,flush=True)
 if save:
  output('tune',rec,values)
  with (work27/'tune.npz').open('wb')as f:np.savez(f,**codes);f.flush();os.fsync(f.fileno())
 return rec,values,codes
if __name__=='__main__':solvebank()
