from factor18 import *
def write_metric(M):
 _,_,_,_,_,_,alpha,bias,_=readold()
 b=Parts();X=np.concatenate([bias[b.wr],alpha[b.wr]],axis=-1)
 W=np.stack([M[:,16:48,16:48],M[:,48:,48:]],axis=1).reshape(-1,32,32)
 a=collapse(W,(2*b.slot[:,None]+np.arange(2)).reshape(-1),768)
 return b,X,a,alpha,bias
def lattice0(M,z):
 from precision15 import lattice
 x=np.linalg.solve(M,z[:,:,None])[:,:,0]
 v,p=lattice(M,x,7,0,8,3)
 return np.c_[p,join4(v/(1<<p)[:,None])],v
def input_code(V):
 q=Parts();rows=[];U=V[:1536]
 x=q.input().astype(float)
 for k in [384,512,640]:
  h,c,y,l=cond(x,U,k,lambda a,b,x:lattice0(a,b))
  v=c[:,1:].astype('u1');shift=c[:,0].astype(int)
  assert np.array_equal(split4(v)*(1<<shift)[:,None],y)
  label=f'V{k}';addr=(h+(shift[h]<<10)).astype('<u2')
  dump(work18/(label+'.four'),addr.tobytes()+v.tobytes())
  t=y[h].astype('<i2')
  np.testing.assert_array_equal(t,y[h]);dump(work18/(label+'.exp'),t.tobytes())
  stat=dict(label=label,keys=k,bytes=3072+8*k,loss=l.sum(),peak=l.max(),used=len(set(h)))
  rows.append(stat);print(stat,flush=True);save18('nibble',rows)
def actions(M):
 b,X,R,alpha,bias=write_metric(M)
 W=stable(R);n=len(X)
 i=np.arange(16);j=i+16
 values=np.stack([bias,alpha],1);H=W[:,np.c_[i,j][:,:,None],np.c_[i,j][:,None,:]]
 terms=np.c_[bias*bias,bias*alpha,alpha*alpha,bias,alpha]
 def energy(y):
  z=np.c_[bias[y],alpha[y]]-X
  return quad(W,z)
 def cat(y):
  z=np.c_[bias[y],alpha[y]];g=np.einsum('nij,nj->ni',W,z-X)
  gr=np.stack([g[:,:16],g[:,16:]],axis=2)-np.einsum('nkij,nkj->nki',H,values[y])
  u=np.stack([H[:,:,0,0],2*H[:,:,0,1],H[:,:,1,1],2*gr[:,:,0],2*gr[:,:,1]],2)@terms.T
  return u-u.min(2,keepdims=True)
 def best(cost):
  if not len(cost):return np.zeros(16,int)
  t=cost.reshape(-1,240);p=[t.sum(0).argmin()];d=t[:,p[0]]
  for _ in range(15):
   m=np.maximum(0,d[:,None]-t).sum(0).argmax();p.append(m)
   d=np.minimum(t[:,m],d)
  p=np.array(p)
  for _ in range(2):
   ans=t[:,p].argmin(1)
   for j in range(16):
    ix=ans==j
    if ix.any():p[j]=t[ix].sum(0).argmin()
  return p
 def assign(cost,banks):
  best=np.full(n,np.inf);p=np.zeros(n,int)
  for a,bk in enumerate(banks):
   z=cost[:,:,bk].min(2).sum(1)
   mask=z<best;best[mask]=z[mask];p[mask]=a
  return best,p
 def optimize(banks,cls,prev=None):
  s=banks[cls];a=b.wr.copy();r=np.arange(n)
  if prev is not None:a=prev.copy()
  z=np.c_[bias[a],alpha[a]]-X
  for turn in range(5):
   for i0 in (i if turn%2==0 else i[::-1]):
    j0=i0+16
    g=np.einsum('nij,nj->ni',W[:,[i0,j0]],z)
    u=bias[s]-bias[a[:,i0],None];v=alpha[s]-alpha[a[:,i0],None]
    d=u*(W[:,i0,i0,None]*u+2*g[:,0,None])+v*(W[:,j0,j0,None]*v+2*g[:,1,None])+2*W[:,i0,j0,None]*u*v
    q=d.argmin(1);z[:,i0]+=u[r,q];z[:,j0]+=v[r,q];a[:,i0]=s[r,q]
  assert np.all(np.any(s[:,None,:]==a[:,:,None],axis=-1))
  return a,energy(a)
 def allassign(banks):
  least=np.full(n,np.inf);A=b.wr.copy();lab=np.zeros(n,int)
  for k,bk in enumerate(banks):
   u,v=optimize(banks,np.full(n,k))
   sel=v<least;A[sel]=u[sel];lab[sel]=k;least[sel]=v[sel]
  return A,lab,least
 cost=cat(b.wr);banks=[best(cost)]
 rows=[]
 for k in [4,8,16,32]:
  # split by potential savings using a fresh 16-code alphabet
  while len(banks)<k:
   err,cls=assign(cost,banks)
   ix=err.argmax();banks.append(best(cost[ix:ix+1]))
   if len(banks)&(len(banks)-1)==0:
    for _ in range(3):
     err,cls=assign(cost,banks)
     banks=[best(cost[cls==j]) if (cls==j).any() else t for j,t in enumerate(banks)]
  table=np.array(banks);raw,cls,loss=allassign(table)
  l0=loss.sum()
  for _ in range(2):
   c=cat(raw);alt=np.array([best(c[cls==j])if (cls==j).any()else t for j,t in enumerate(table)])
   z,s=optimize(alt,cls,raw)
   for j0 in range(k):
    ix=cls==j0
    if s[ix].sum()<loss[ix].sum():table[j0]=alt[j0];raw[ix]=z[ix];loss[ix]=s[ix]
   z,g,f=allassign(table);ix=f<loss;raw[ix]=z[ix];cls[ix]=g[ix];loss[ix]=f[ix]
  code=join4((raw[:,:,None]==table[cls,None,:]).argmax(2),0)
  assert np.array_equal(table[cls[:,None],split4(code,0)],raw)
  L=quad(R,np.c_[bias[raw],alpha[raw]]-X)
  q=Parts();q.T[:,24:]=raw.reshape(384,32);label=f'Q{k}r';q.save(label)
  dump(work18/(label+'.pack'),cls.astype('u1').tobytes()+code.tobytes()+table.astype('u1').tobytes())
  stat=dict(label=label,keys=k,bytes=768+768*8+k*16,separate=768+768*8+k*32,loss=L.sum(),start=l0,refined=loss.sum(),peak=L.max())
  rows.append(stat);print(stat,flush=True);save18('actions',rows)
if __name__=='__main__':
 M,V,n=data()
 if 'V'in sys.argv:input_code(V)
 if 'A'in sys.argv:actions(M)
