from twenty import *
import numpy as np,math
G=np.array([0,1,1,1,2,2,2,9,9,9,10,10,10,13,13,13,13,3,4,5,6,6,6,6,14,14,14,14,7,8,11,12,15,16,17,18,19])
K=np.array([30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18])
def joint(part):
 z=np.fromfile(work20/(part+'.joint'),'<f8').reshape(37,7776)
 a=z[:,32:].reshape(37,88,88);u=a+np.tril(a,-1).transpose(0,2,1)
 q={v['i']:v['hash']for v in tab20('stats_'+part)if v['stream']=='1'}
 assert all(r['digest']==q[r['i']] and co[r['i']]['part']==part for r in tab20('joint_'+part))
 return u,z[:,2:32]
spec=[v for v in tab16('mixed_layout')if v['key']=='Z4']
assert [int(v['row'])for v in spec]==list(range(354))
def basis(k):
 x=np.eye(56)
 if k=='none':return x[:0]
 if k=='bias':return x[:2]
 if k=='current':return x[8:24]
 if k=='joint':return x[8:24]+x[24:40]
 if k=='whole':return x
 raise KeyError(k)
def activity():
 m=0
 for r in spec:m+=int(r['active'])*(int(r['conditions'])+2*(int(r['conditions'])>1))
 return m
def estimate(M,B):
 n=len(B)
 H=B@M[:,:56,:56]@B.T
 R=H+np.eye(n)*(.001*np.diagonal(H,axis1=1,axis2=2)+64)[:,None,:]
 u=B@M[:,:56,56:]
 coeff=np.linalg.solve(R,u) if n else u
 S=M[:,56:,56:]-np.swapaxes(u,1,2)@coeff
 return S,coeff,R
def quant(beta,theta):
 if not beta.size:return np.zeros((len(beta),0),np.int16),np.zeros(len(beta),int)
 n,d=beta.shape;best=np.full(n,np.inf);v=np.zeros((n,d),np.int16);ix=np.zeros(n,int)
 for e in range(9):
  h=2.**(e-6);x=np.clip(np.rint(beta/h),-127,127)*h
  g=np.einsum('nij,nj->ni',theta,x-beta)
  for j in range(d):
   a=np.clip(np.rint((x[:,j]-g[:,j]/theta[:,j,j])/h),-127,127)*h-x[:,j]
   x[:,j]+=a;g+=a[:,None]*theta[:,j]
  L=((x-beta)*g).sum(1);improve=L<best
  v[improve]=np.rint(64*x[improve]).astype(int)
  ix[improve]=e;best[improve]=L[improve]
 return v,ix
def metric(M,theta):
 return np.einsum('ni,nij,nj->n',theta,M,theta).sum()
def budget():
 M,n=joint('train');T,_=joint('select')
 for j in range(354):
  v=spec[j];g=int(v['g']);assert n[G==g,int(v['j'])].sum()==int(v['active'])
 order=[];list0=[];compiled=[];summaries=[]
 rate0=activity()
 tests0=sum(int(v['conditions'])for v in spec)
 for mode in ('none','bias','current','joint','whole'):
  B=basis(mode)
  S,W,R=estimate(M,B)
  # Z4 evaluates a contribution only if the corresponding condition is present.
  # Keep constants here, even if some can later be folded into intercepts.
  masks=np.array([(1<<int(t))-1 for t in K],dtype=np.uint32)
  phi=np.zeros((20,32));phi[:,-1]=1.
  pending=set();row=np.zeros((354,3));weights=np.zeros((20,32,32))
  for g in range(20):
   weights[g]=S[G==g].sum(axis=0)
   phi[g,:K[g]]=-1
  for j,a in enumerate(spec):
   g,k,c,active,bits=[int(a[u])for u in ('g','j','conditions','active','bits')]
   assert j==int(K[:g].sum())+k
   if c:pending.add(j)
   row[j]=[c,active*(c+2*(c>1)),bits*(1<<c)/8 if c else 0]
  tests,traffic,tables=row.sum(axis=0);cap0=tables
  def price(j):
   c,rate,tbl=row[j]
   return .55*rate/rate0+.15*c/tests0+.30*tbl/cap0
  def state(tag):
   D=phi[G]
   beta=np.einsum('nij,nj->ni',W,D)
   u,ex=quant(beta,R)
   v=u@B;assert np.max(abs(v))<=32767
   full=np.concatenate((-v/64,D),axis=1)
   # when all actual contributions are retained, clipping is exact and needs no fill
   unchanged=np.array([masks[g]==(1<<int(K[g]))-1 for g in G])
   v[unchanged]=0.;full[unchanged]=0.
   p=metric(M,full);d=metric(T,full)
   desc=mode+'_'+str(tag)
   cost=(len(B)+1)*int(np.count_nonzero(~unchanged)) if len(B) else 0
   summaries.append(dict(label=desc,kind=mode,index=len(compiled),kept=len(pending),tests=int(tests),work=100*traffic/rate0,weights=tables,linear=cost,train=p,test=d,peak=int(np.max(abs(v)))))
   buf=masks.astype('<u4').tobytes()+v.astype('<i2').tobytes()
   compiled.append(buf)
  zones=[5,12,24,40,60,80,100]
  while pending:
   grad=np.einsum('gij,gj->gi',weights,phi)
   def cost(j):
    g=int(spec[j]['g']);k=int(spec[j]['j'])
    return (2*grad[g,k]+weights[g,k,k])/price(j),j
   c,j=min(cost(r) for r in pending)
   g=int(spec[j]['g']);k=int(spec[j]['j']);a=price(j)
   order.append(dict(mode=mode,idx=j,g=g,j=k,removed=1+sum(int(v['conditions'])>0 for v in spec)-len(pending),loss=c*a,proxy=a))
   masks[g]^=np.uint32(1<<k);phi[g,k]=0;pending.remove(j)
   tests-=row[j,0];traffic-=row[j,1];tables-=row[j,2]
   while zones and (traffic<=rate0*(1.-zones[0]/100)+1.e-7 or not pending):
    state(zones.pop(0))
 with (work20/'sparse.bin').open('wb')as fp:fp.write(b''.join(compiled));fp.flush();os.fsync(fp.fileno())
 save20('order',order);save20('sparse',summaries)
 for q in summaries:print(q['label'],q['kept'],round(q['work'],2),q['linear'],int(q['test']))
if __name__=='__main__':budget()
