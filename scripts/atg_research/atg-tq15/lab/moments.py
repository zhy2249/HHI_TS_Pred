from shape import *
dNames=['res','ac','grad_x','grad_y','high','pred','grad','boundary','dc','taper','sign','lap','odd','axis']
# Columns preserving TU reflection structure, normalized jointly by nominal quantizer.
def make(i):
 stacks=[]
 for a,p,r,q,e0,e,f in fields(point(i)):
  u,lam,t=derivative(a,p,r,q)
  K=(q!=0).sum((1,2));B=(abs(q)>1).sum((1,2));N=r.shape[1]*r.shape[2]
  # Explicit per-pixel directions. No clipping/rounding in this diagnostic.
  b=8*t;z=p+r
  near=np.pad(z,((0,0),(1,1),(1,1)),mode='edge')
  med=near[:,:-2,1:-1]+near[:,2:,1:-1]-2*z
  d0=np.clip(u[10],-b,b)
  a0=[np.clip(u[0],-b,b),np.clip(u[2],-b,b),np.clip(u[4],-b,b),np.clip(u[5],-b,b),np.clip(u[6],-b,b),np.clip(u[11],-b,b),d0,u[7]*t,u[1]*t,u[9],u[15]*t,u[8],u[3]*t,np.clip(med,-b,b)]
  A=np.stack(a0,1).astype(float).reshape(len(r),len(a0),N)
  E=np.stack([e0,e,f],1).reshape(len(r),3,N)
  scale=1/lam[:,None,None]
  G=(A@A.transpose(0,2,1))*scale
  D=(A@E.transpose(0,2,1))*scale
  h=np.c_[a[:,[0,3,4,5,6,7,8,11,15,16]],K,B,t[:,0,0],np.max(abs(r),axis=(1,2))]
  stacks.append((h,G[:,np.triu_indices(len(a0))[0],np.triu_indices(len(a0))[1]],D))
 h,G,D=[np.concatenate(t)for t in zip(*stacks)]
 np.savez_compressed(cache/f'gram{i}.npz',h=h.astype('i4'),G=G.astype('f4'),D=D.astype('f4'))
 return i,len(h)
def getm(i):
 f=np.load(cache/f'gram{i}.npz');h=f['h'];d=f['D'].astype(float);v=f['G'].astype(float)
 n=d.shape[1];a,b=np.triu_indices(n);g=np.zeros((len(v),n,n));g[:,a,b]=g[:,b,a]=v
 return h,g,d
if __name__=='__main__':
 ii=ids('learn','select')if 'all'not in sys.argv else ids()
 with ProcessPoolExecutor(3)as ex:
  for r in ex.map(make,ii):print(r,flush=True)
