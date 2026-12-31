import struct
from join15 import *
def lattice(M,x,maxcode=7,low=0,high=8,depth=3):
 # search binary shared scales, preserving actual directions under the full within-row metric
 n,d=x.shape;best=np.full(n,np.inf);enc=np.zeros_like(x);ep=np.zeros(n,'i')
 R=stable(M)
 for j in range(low,high+1):
  fac=1<<j
  w=np.clip(np.rint(x/fac),-maxcode,maxcode)*fac
  g=np.einsum('kij,kj->ki',R,w-x)
  for k in range(depth):
   for i in (range(d) if k%2==0 else range(d-1,-1,-1)):
    dx=np.clip(w[:,i]/fac-np.rint(g[:,i]/(fac*R[:,i,i])),-maxcode,maxcode)*fac-w[:,i]
    w[:,i]+=dx;g+=R[:,i]*dx[:,None]
  score=quad(R,w-x)
  use=score<best;best[use]=score[use];ep[use]=j;enc[use]=w[use]
 return enc,ep
def input15(V):
 b,cmap,stop,state,T,ex,alpha,bias,W=readold()
 z=T[:1536];R=V[:1536]
 rows=[]
 for i,(label,bits,s,l)in enumerate([('D4',7,0,8),('D5',15,0,7),('D6',31,0,6),('C2',127,2,2),('C3',127,3,3),('C4',127,4,4)]):
  val,exp=lattice(R,z,bits,s,l)
  code=(val/(1<<exp)[:,None]).astype('i1')
  assert np.all(code*(1<<exp)[:,None]==val)
  y=b.copy();y[:768]=exp[::2]+16*exp[1::2];y[1528:1528+16*1536]=code.view('u1').ravel()
  loss=quad(R,val-z)
  rows.append(dict(version=label,loss=loss.sum(),maxcost=loss.max(),nonzero=np.any(code!=0,axis=1).sum(),changed=(val!=z).sum()))
  dump(work15/(label+'.dat'),y.tobytes())
 save15('input_costs',rows)
def dec(k):
 t=(work15/(k+'.pool')).read_bytes()
 n,h=struct.unpack_from('<HH',t)
 s=np.frombuffer(t,offset=4,dtype='u1'if n<=256 else '<u2',count=h)
 j=4+s.nbytes
 e=np.frombuffer(t,offset=j,dtype='u1',count=n)
 d=np.frombuffer(t,offset=j+n,dtype='i1',count=16*n).reshape(-1,16)*(1<<e.astype(int))[:,None]
 pair=np.frombuffer(t,offset=j+n+16*n,dtype='u1').reshape(n,2,16)
 _,_,_,_,_,_,a,b,_=readold()
 return np.c_[d,b[pair[:,0]],a[pair[:,0]],b[pair[:,1]],a[pair[:,1]]],s
def bestread(A,r,x):
 H=A[:,:16,:16];f=r[:,:16]-np.einsum('tij,tj->ti',A[:,:16,16:],x[:,16:])
 opt=np.linalg.solve(H,f[:,:,None])[:,:,0]
 y,e=lattice(H,opt,7)
 z=x.copy();z[:,:16]=y
 return z
def palette(A,r,x,alpha,bias,count):
 # For each update coordinate fit the ideal 2-vector conditionally on the current remaining parameters.
 G=np.einsum('kij,kj->ki',A,x)-r
 B=np.r_[16:32,48:64];D=B+16
 aa=A[:,B,B].ravel();ab=A[:,B,D].ravel();bb=A[:,D,D].ravel()
 u=x[:,B].ravel();v=x[:,D].ravel()
 f=G[:,B].ravel()-aa*u-ab*v;g=G[:,D].ravel()-ab*u-bb*v
 loss=np.stack([aa,2*ab,bb,2*f,2*g],axis=1)@np.stack([bias*bias,alpha*bias,alpha*alpha,bias,alpha])
 loss-=loss.min(axis=1,keepdims=True)
 sel=[int(np.argmin(loss.sum(axis=0)))];err=loss[:,sel[0]]
 for i in range(1,count):
  j=int(np.argmin(np.minimum(loss,err[:,None]).sum(axis=0)))
  sel.append(j);err=np.minimum(err,loss[:,j])
 sel=np.array(sel,dtype='i')
 for _ in range(4):
  ids=loss[:,sel].argmin(axis=1)
  for i in range(count):
   if (ids==i).any():sel[i]=loss[ids==i].sum(axis=0).argmin()
 return np.unique(sel)
def reduce15(M,k):
 old,cmap,stop,state,T,ex,alpha,bias,W=readold()
 Z,lab=dec(k);met=Metric(W,stable(M))
 A,r=met.aggregate(lab,len(Z))
 rows=[]
 for label,n,read in [('R4',240,True),('P4',16,False),('P6',64,False),('RP',16,True)]:
  x=Z.copy();sel=palette(A,r,x,alpha,bias,n)if n<240 else np.arange(240)
  x0=bestread(A,r,x)if read else x.copy()
  z=x0.copy();g=np.einsum('tij,tj->ti',A,z)-r
  for it in range(3):
   for i in [*range(16,32),*range(48,64)]:
    j=i+16
    a=bias[sel][None,:]-z[:,i,None];b=alpha[sel][None,:]-z[:,j,None]
    w=(A[:,i,i,None]*a+2*g[:,i,None])*a+(A[:,j,j,None]*b+2*g[:,j,None]+2*A[:,i,j,None]*a)*b
    q=w.argmin(axis=1);dx=a[np.arange(len(z)),q];dy=b[np.arange(len(z)),q]
    z[:,i]=bias[sel[q]];z[:,j]=alpha[sel[q]]
    g+=A[:,i]*dx[:,None]+A[:,j]*dy[:,None]
   if read:z=bestread(A,r,z);g=np.einsum('tij,tj->ti',A,z)-r
  value=quad(M,z[lab]-W).sum()
  rows.append(dict(base=k,mode=label,palette=len(sel),loss=value))
  # expanded() represents the exact integer values using the minimal shift
  expanded((z,lab),label+k)
 save15('palette_'+k,rows)
if __name__=='__main__':
 M,V,n=data();input15(V)
 for key in sys.argv[1:]:reduce15(M,key)
