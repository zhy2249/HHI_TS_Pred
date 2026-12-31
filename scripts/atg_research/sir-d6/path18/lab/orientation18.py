from factor18 import *
from compact15 import discrete,columns
from project15 import matrix,solve

def prior():
 g,H,n=matrix('B384_0','train')
 x,A,f=solve(g,H,columns['cover'],256)
 b=Parts();R=collapse(A,b.slot,384);r=collapse(f,b.slot,384)
 t=np.linalg.solve(R,r[:,:,None])[:,:,0]
 def proj(H,r,old):
  w,j,h=discrete(np.linalg.solve(H,r[:,:,None])[:,:,0],H,r,4,2)
  assert np.min(j)>=3 and np.max(j)<=13
  j=np.maximum(6,j)
  w=np.rint(h/(355./(2**24)*(1<<j.astype(int)))[:,None]).astype('i1')
  p=w*(355./(2**24)*(1<<j.astype(int)))[:,None]
  return np.c_[w,j],p
 rows=[]
 for k in (32,64,128,192):
  q=Parts();h,C,y,l=cond(t,R,k,proj,5)
  powers=C[:,32].astype(int)-6;w=C[:,:32].astype(int)
  codes=(7+w[:,:16]+16*(7+w[:,16:])).astype('u1')
  q.prior[:]=codes[h];q.A[:]=(q.A&8191)+(powers[h[q.slot]]<<13)
  label=f'P{k}';q.save(label)
  dump(work18/(label+'.map'),h.astype('u1').tobytes()+codes.tobytes())
  stat=dict(label=label,keys=k,bytes=384+16*k,loss=l.sum(),peak=l.max(),used=len(set(h)))
  rows.append(stat);print(stat,flush=True);save18('priors',rows)

def extra():
 b=Parts()
 q=Parts();L=q.lift;w=L[128:].view('i1').reshape(256,16).astype(int)*(1<<split4(L[:128].reshape(1,-1),0).ravel())[:,None]
 R=b.plus.astype(int)*(1<<split4(b.e.reshape(1,-1),0).ravel())[:,None]
 for k in [3,4]:
  s=np.clip(np.rint(w/(1<<k)),-127,127).astype('i1')
  q.lift[128:]=s.ravel().view('u1');q.lift[:128]=17*k;q.save(f'L8{k}')
 for name,W in [('L',w),('T',R)]:
  for bits in [3,4]:
   q=Parts();peak=(1<<(bits-1))-1
   pos=np.arange(0,10)
   value=1<<pos[None,:,None]
   u=np.clip(np.rint(W[:,None]/value),-peak,peak).astype('i1')
   where=np.argmin(np.sum((W[:,None]-u*value)**2,axis=-1),axis=1)
   r=u[np.arange(len(u)),where]
   if name=='T':q.plus[:]=r;q.e[:]=join4(where[None],0).ravel()
   else:q.lift[:128]=join4(where[None],0).ravel();q.lift[128:]=r.ravel().view('u1')
   q.save(name+str(bits))
 for k in [3,4,5]:
  q=Parts();Q=1<<(k-1)
  q.move[:]=np.clip(np.rint(q.move.astype(float)*Q/104),-Q,Q-1)*(104//Q)
  q.save(f'M{k}')
 u=split4(b.code,5).reshape(48,4,2,16)
 for k in [1,2]:
  q=Parts();y=np.rint(u.reshape(48,k,4//k,2,16).mean(2))
  q.code[:]=join4(np.repeat(y,4//k,axis=1).reshape(384,16),5);q.save(f'C{k}')

def alphabet():
 M,V,n=data()
 _,_,_,_,_,_,alpha,bias,_=readold()
 b=Parts();X=np.concatenate([bias[b.wr],alpha[b.wr]],axis=-1)
 W=np.stack([M[:,16:48,16:48],M[:,48:,48:]],axis=1).reshape(-1,32,32)
 a=collapse(W,(2*b.slot[:,None]+np.arange(2)).reshape(-1),768)
 R=stable(a)
 row=np.arange(len(X));levels=np.stack([bias,alpha],1)
 rows=[]
 # optimize the alphabet of affine responses, with cross-lane error compensation
 for groups,K in [(1,16),(4,16),(16,16),(1,32),(1,64)]:
  banks=[];use=np.zeros((768,16),'u1')
  for start in range(groups):
   items=np.arange(start,16,groups);v=np.stack([items,16+items],1)
   masks=R[:,v[:,:,None],v[:,None,:]].reshape(-1,2,2)
   k=b.wr[:,items].reshape(-1)
   # identical actions carry one shared cost, even if different IDs caused them
   H=collapse(masks,k,len(levels))
   g=Metric(levels,H).table(levels);v0=g.sum(0).argmin()
   sel=[v0];err=g[:,v0].copy()
   for j in range(1,K):
    kk=np.maximum(0,err[:,None]-g).sum(0).argmax()
    sel.append(kk);err=np.minimum(err,g[:,kk])
   palette=np.array(sel)
   idx=g[:,palette].argmin(axis=1)[k].reshape(len(b.wr),-1)
   use[:,items]=idx;banks.append(palette)
  banks=np.array(banks)
  initial=None
  for turn in range(5):
   lab=banks[np.arange(16)%groups,use]
   z=np.c_[bias[lab],alpha[lab]]-X
   loss=quad(a,z)
   if initial is None:initial=loss.sum()
   for i in range(16):
    j=i+16;pal=banks[i%groups]
    grad=np.einsum('nkj,nj->nk',R[:,[i,j]],z)
    u=bias[pal][None]-bias[lab[:,i],None];v=alpha[pal][None]-alpha[lab[:,i],None]
    d=u*(R[:,i,i,None]*u+2*grad[:,0,None])+v*(R[:,j,j,None]*v+2*grad[:,1,None])+2*R[:,i,j,None]*u*v
    w=d.argmin(1);z[:,i]+=u[row,w];z[:,j]+=v[row,w];use[:,i]=w
   if turn in (1,3):
    for b0 in range(groups):
     indices=np.arange(b0,16,groups)
     for j0 in range(K):
      ri,ji=np.where(use[:,indices]==j0);ji=indices[ji]
      if not len(ri):continue
      G=np.zeros_like(z);G[ri,ji]=1;G[ri,ji+16]=1
      U=G.copy();U[:,16:]=0;T=G-U
      grad=np.einsum('nij,nj->ni',R,z)
      q=banks[b0,j0];f=bias-bias[q];h=alpha-alpha[q]
      val=quad(R,U).sum()*f**2+quad(R,T).sum()*h**2+2*np.einsum('ni,nij,nj->',U,R,T)*f*h+2*(grad*U).sum()*f+2*(grad*T).sum()*h
      k=val.argmin();z+=f[k]*U+h[k]*T;banks[b0,j0]=k
  lab=banks[np.arange(16)%groups,use]
  l=quad(a,np.c_[bias[lab],alpha[lab]]-X)
  q=Parts();q.T[:,24:]=lab.reshape(384,32);label=f'Q{K}g{groups}';q.save(label)
  dump(work18/(label+'.map'),use.tobytes()+banks.astype('u1').tobytes())
  stat=dict(label=label,keys=K,groups=groups,bytes=768*2*int(np.log2(K))+K*groups,loss=l.sum(),initial=initial,peak=l.max())
  rows.append(stat);print(stat,flush=True);save18('alphabet',rows)
if __name__=='__main__':
 if 'E'in sys.argv:extra()
 if 'P'in sys.argv:prior()
 if 'Q'in sys.argv:alphabet()
