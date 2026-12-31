from sparse13 import *
def cluster(H,d,K,D=8,steps=12):
 # regularized metric per context. Freeze prototype 0 at zero. Greedy seeds + exact metric updates.
 M=H[:,:D,:D].copy()
 M+=np.eye(D)*(64+.12*np.diagonal(M,axis1=1,axis2=2))[:,None,:]
 r=d[:,:D]
 def fit(m,z):return np.linalg.solve(m,z[...,None])[...,0]
 x=fit(M,r)
 def dot(x,y):return np.einsum('ij,ij->i',x,y)
 def dist(y):return .5*(M.reshape(len(x),-1)@np.einsum('ki,kj->kij',y,y).reshape(len(y),-1).T)-r@y.T
 q=np.zeros((K,D))
 opt=-.5*dot(x,r);err=np.zeros_like(opt)
 for i in range(1,K):
  j=np.argmax(err-opt)
  q[i]=x[j];err=np.minimum(err,.5*np.einsum('ijk,j,k->i',M,x[j],x[j])-np.einsum('ij,j->i',r,x[j]))
 for i in range(steps):
  z=dist(q).argmin(axis=1)
  A=np.zeros((K,D,D));b=np.zeros((K,D));np.add.at(A,z,M);np.add.at(b,z,r)
  k=A[:,0,0]>0;k[0]=False;q[k]=fit(A[k],b[k])
 def quant(q):
  return np.clip(np.rint(q*256),-127,127).astype('i1')
 a=quant(q);y=a/256.
 for _ in range(4):
  z=dist(y).argmin(axis=1)
  A=np.zeros((K,D,D));b=np.zeros((K,D));np.add.at(A,z,M);np.add.at(b,z,r)
  k=A[:,0,0]>0;k[0]=False
  # coordinate minimum in the signed integer lattice
  for col in range(D):
   s=b[k,col]-dot(A[k,col,:],y[k])
   y[k,col]=np.clip(np.rint((y[k,col]+s/A[k,col,col])*256),-127,127)/256.
 z=dist(y).argmin(axis=1)
 return z.astype('u1'),quant(y)
def model13():
 _,B,g,H,n,t=problem()
 p=np.load(work13/'pool.npz')
 specs=[];data=[];Y=[];P=[]
 for flavor,cols in dict(fixed=[],init=[12],rate=[12,*range(40,46)],joint=[*range(8),12,*range(40,46)],pulse=[*range(8),12],drift=[*range(40,46)]).items():
  v=project(p['g'],p['H'],cols,4.,.15) if cols else np.zeros((37,48))
  v=np.clip(np.rint(v*4096),-32767,32767)/4096.
  anchor=v[t];r=g-np.einsum('ijk,ik->ij',H,anchor)
  for k in [0,32,128,256,1362]:
   if k==0: local=np.zeros_like(g)
   elif k==1362:local=project(r,H,list(range(8)),64.)
   else:
    z,q=cluster(H,r,k)
    assert np.all(z[t<0]==0)
    local=np.zeros_like(g);local[:,:8]=q[z]/256.
   m=dict(key=len(specs),flavor=flavor,groups=k)
   specs.append(m);Y.append(anchor+local);P.append(v)
   if 0<k<1362:
    common=np.rint(v[:,[*range(8),12,*range(40,46)]]*4096).astype('<i2')
    data.append((m,z,q,common))
 return specs,np.stack(Y),np.stack(P),t,data
def main():
 names,Y,P,t,data=model13()
 out=test(names,Y,P,t,'lloyd',True)
 for k,a in by(out,lambda r:r['key']).items():
  print(k,a[0]['flavor'],a[0]['groups'],*[round(v['gain'],5)for v in a])
 for m,z,q,v in data:
  b=work13/('code'+str(m['key'])+'.bin')
  with b.open('wb')as f:
   for c in (z,q,v):f.write(c.tobytes())
   f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
