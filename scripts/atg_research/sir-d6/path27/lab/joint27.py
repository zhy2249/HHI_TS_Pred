from system27 import *
def reads(K,r0):
 a=np.load(work27/'trust.npz')
 k={16:3,32:16}[K]+(1 if r0==2 else 0)
 return [a[f'{k}_{j}'].astype(int) for j in range(5)]
def load(K):
 ix,steps,dread,C,l,S=inputs(K)
 H=np.fromfile(work27/f'coupled{K}.f64','<f8').reshape(64*K+3,64*K+3)
 R=H[:-3,:-3];c=H[:-3,-3:];v=H[-3:,-3:].diagonal()
 T=expand(C)[:,:,1:].transpose(0,2,1).reshape(-1)
 assert T.shape==(64*K,)
 M=adjoint()[0];g=np.zeros((2,64*K))
 for m in (0,1):
  for offset in range(4):
   np.add.at(g[m],ix+offset*16,M[m,:,16*(1+offset):16*(2+offset)])
 return C,l,S,R,c,v,T,g
def asnum(v):return expand(v)[:,:,1:].transpose(0,2,1).reshape(-1)
def code(K,H,b,ini,loops=4):
 def calc(x):return x@H@x-2*x@b
 old=asnum(ini);cost=calc(old)
 q=ini.copy();u=old.copy();residual=H@u-b
 for it in range(loops):
  for j in (range(16)if not it%2 else reversed(range(16))):
   ix=(np.arange(K)[:,None]*64+np.arange(4)[None,:]*16+j)
   T=H[ix[:,:,None],ix[:,None,:]]
   goal=(T@u[ix][:,:,None])[:,:,0]-residual[ix]
   G=np.zeros((K,5,5));g=np.zeros((K,5));G[:,1:,1:]=T;g[:,1:]=goal
   a=snap(G,g,q[:,j].copy(),False)
   d=expand(a)[:,1:]-u[ix]
   if not d.any():continue
   m=ix.ravel();v=d.ravel()
   change=2*(v@residual[m])+v@H[np.ix_(m,m)]@v
   if change<1.e-17:
    q[:,j]=a
    u[m]+=v;residual+=H[:,m]@v
   else:
    for e,z in enumerate(d):
     m=ix[e]
     if 2*z@residual[m]+z@T[e]@z<0:
      q[e,j]=a[e];u[m]+=z;residual+=H[:,m]@z
  change=calc(u)
  assert change<=cost+1.e-9,(change,cost)
  cost=change
 assert np.allclose(u,asnum(q),rtol=0.,atol=1.e-12)
 return q
def build(save=True):
 origin=old()[1]
 rec=[dict(model=0,method='original',K=16,bytes=10112,desc='0')];samples=[origin];stat=[];ctl={}
 for K in (16,32):
  C,l,Q,R,c,v,T,G=load(K);d=R.diagonal()
  base=np.tile(np.repeat([1e-10,1e-12,1e-10,1e-12],16),K)
  for r0 in (0,1,2):
   _,l0,Q0,alpha,index=reads(K,r0);assert np.array_equal(l,l0)and np.array_equal(Q0,Q)
   if not r0:index=origin[:,:,0]+7
   for gain,mode,guard in [(0.,0,.02),(.25,0,.08),(.6,0,.08),(1.,0,.16),(.5,1,.08)]:
    H=R+np.diag(guard*(d+d.reshape(K,64).mean(0).repeat(1)[np.arange(K*64)%64]*.05)+base)
    rhs=H@T-c[:,r0]+gain*G[mode]*.5
    W=code(K,H,rhs,C,6)
    s=asnum(W)-T
    physical=s@(R@s)+2*s@c[:,r0]+v[r0]
    bits=3 if r0==2 else 4
    bytes0=3072+(K-1).bit_length()*48+K*64+bits*768+(K*4 if bits==3 else 0)
    out=W[l[:,None],Q].copy()
    out[:,:,0]=alpha[l[:,None],index]if bits==3 else index-7
    assert np.all(out[:,:,0]-origin[:,:,0]==(inputs(K)[2][r0-1]if r0 else 0))
    i=len(rec);name=f'g{gain}_m{mode}_w{r0}'
    info=dict(model=i,method='joint'+str(bits),K=K,bytes=bytes0,desc=name)
    stat.append(dict(**info,old=v[r0],new=physical,gain=G[mode]@s,limit=guard))
    rec.append(info);samples.append(out)
    for j,f in enumerate((W,l,Q,alpha,index)):ctl[str(i)+'_'+str(j)]=f.astype('<i2')
    if save:print(i,K,name,round(physical,5),round(G[mode]@s,5),flush=True)
 if save:
  output('reduced',rec,samples);save27('shadow_joint',stat)
  with (work27/'reduced.npz').open('wb')as f:np.savez(f,**ctl);f.flush();os.fsync(f.fileno())
 return rec,samples,ctl
if __name__=='__main__':build()
