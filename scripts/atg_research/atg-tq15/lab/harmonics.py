from square import *
import sys
# Causal designation uses only within-TU E P signs; no raw pixels.
def stack(b):
 width,height,j,u=b['wid'],b['h'],b['j'],b['u'];Q=b['n'];sign=np.sign(b['o'])*b['ep'];kk=u
 for w,h in np.unique(np.c_[width,height],axis=0):
  locs=np.flatnonzero((width==w)&(height==h));assert np.all(np.diff(locs)==1)
  k=np.flatnonzero((width[u]==w)&(height[u]==h));t=u[k]-locs[0]
  xy=stencil(int(w),int(h))[0]
  x,y=xy[j[k]].T;pos=t*w*h+y*w+x
  fill=lambda:np.zeros((len(locs),h,w),'i4')
  C=fill();C.flat[pos]=sign[k]
  N=fill();N.flat[pos]=Q[k]
  E=fill();E.flat[pos]=np.sign(b['o'][k])
  yield k,pos,C,N,E
def evaluate(C,N,name,clip=1):
 A=C*np.minimum(clip,N)
 def adj(axis,d,a):
  x=np.zeros_like(a)
  if axis==1:x[:,d:]+=a[:,:-d];x[:,:-d]+=a[:,d:]
  else:x[:,:,d:]+=a[:,:,:-d];x[:,:,:-d]+=a[:,:,d:]
  return x
 if name in ['sum2','sum4','sum6','sum1','sum3']:
  d=int(name[-1]);return adj(1,d,A)+adj(2,d,A)
 if name=='diag2':return adj(1,2,adj(2,2,A))
 if name=='stripe':
  a,b=np.indices(A.shape[1:]);z=np.zeros_like(A)
  for k in [0,1]:
   z+=np.where(a%2==k,np.where(a%2==k,A,0).sum(1,keepdims=True),0)
   z+=np.where(b%2==k,np.where(b%2==k,A,0).sum(2,keepdims=True),0)
  return z-2*A
 if name=='triangle':return A@A.transpose(0,2,1)@A-A*((A*A).sum(1,keepdims=True)+(A*A).sum(2,keepdims=True)-A*A)
 if name=='near3':return adj(1,1,A)*adj(2,1,A)*adj(1,1,adj(2,1,A))
 if name=='square3':
  p=np.arange(A.shape[1])^1;q=np.arange(A.shape[2])^1
  return A[:,p,:]*A[:,:,q]*A[:,p,:][:,:,q]
 raise ValueError(name)
def signal(b,mode='ep'):
 names=['sum2','diag2','sum4','sum6','sum1','sum3','stripe','triangle','near3','square3']
 v=np.zeros((len(b['u']),len(names)),'f4')
 for k,pos,C,N,E in stack(b):
  anchor=C if mode=='ep'else E
  for j,t in enumerate(names):v[k,j]=evaluate(anchor,N,t).flat[pos]
 return names,v.astype(float)
def one(i):
 b=batch(i)
 out1=[]
 for mode in ['ep','all']:
  n,v=signal(b,mode);k=b['n'];a=b['w'];g=b['g'];c=b['I'][b['u']]
  for j,t in enumerate(n):
   for tag,sel in [('zero',k==0),('active',k>0),('all',k>=0),('dc',b['j']==0)]:
    z=v[sel,j]*g[sel];w=a[sel]
    out1.append(dict(i=i,mode=mode,t=t,tag=tag,samples=int((z!=0).sum()),M=w@(z**2),D=w@(b['err'][sel]*z),F=w@(b['post'][sel]*z)))
 return out1
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(one,ids('learn')))
 write('harmonics',sum(r,[]))
 for y in zip(*r):
  q=y[0]
  if q['tag']!='zero': continue
  m,d,f=np.mean([[v[k]for k in ['M','D','F']]for v in y],0);a=d/max(m,1e-12)
  print(q['mode'],q['t'],np.round([m,a,d*a,2*f*a-d*a],6))
