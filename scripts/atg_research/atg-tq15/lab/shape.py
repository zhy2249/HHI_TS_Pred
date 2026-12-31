"""Read historical TU numeric records. Compute projections only, no inverse transform or codec calls."""
from dataset import *
import sys
axes=['gain','DC','AC','HF','X','Y','lap','corners','texture','edge','unsharp','smooth','prediction','noise','unit','sign']
def fields(k,dct=False):
 p=P(os.environ['D'])/'data'/k['case'];hdr=js(p/'start.json')
 assert hdr['hash']==sha(p/'tu.bin')==k['data_sha']and hdr['stream']==k['stream_sha'] and hdr['reference']==k['recon_sha']and hdr['bits']==int(k['whole_bits'])
 assert sha(p/'rdo.bin')==k['rdo_sha']and sha(p/'post.i16')==k['post_sha']
 A=np.fromfile(p/'tu.bin','<i4');B=np.fromfile(p/'rdo.bin','<i2');E=np.memmap(p/'post.i16','<i2','r').reshape(hdr['n'],hdr['h'],hdr['w'])
 a=u=0;coll={}
 while a<len(A):
  q=A[a:a+26];fr,x,y,w,h=map(int,q[:5]);n=w*h
  v=A[a+26:a+26+n*6].reshape(n,6);a+=26+6*n
  if q[12]:continue
  assert np.array_equal(B[u:u+16].view('i4')[:5],q[:5])
  if dct and (q[11] or q[15] or q[16]):u+=16+n;continue
  coll.setdefault((w,h),[]).append((q,v,B[u+16:u+16+n],E[fr,y:y+h,x:x+w]))
  u+=16+n
 assert a==len(A)and u==len(B)
 for (w,h),rows in coll.items():
  n=w*h;batch=max(1,180000//n)
  for i in range(0,len(rows),batch):
   r=rows[i:i+batch];a=np.stack([z[0]for z in r]);y=np.stack([z[1]for z in r])
   tr=lambda x:np.asarray(x).reshape(len(r),h,w).astype('i4')
   orig,pred,res,q=[tr(y[:,:,j])for j in range(4)]
   err=orig-pred-tr([z[2]for z in r]);post=tr([z[3]for z in r]);old=orig-pred-res
   yield a,pred,res,q,old,err,post
def derivative(a,p,r,q):
 N=r.shape[1]*r.shape[2];IQ=a[:,5];I=a[:,8];Q=a[:,7];K=(q!=0).sum((1,2))
 lam=.57*2**((Q+.25)/3)
 k=np.clip(IQ,0,55);t=np.clip((np.array([16,18,20,23,25,29])[k%6]*(1<<(k//6))+32)//64,1,48)[:,None,None]
 z=p+r
 def shifts(v):
  x=np.pad(v,((0,0),(1,1),(1,1)),mode='edge')
  return [x[:,1+i:v.shape[1]+1+i,1+j:v.shape[2]+1+j]-v for i,j in [(-1,0),(1,0),(0,-1),(0,1)]]
 def pulse(x):return 2*np.clip(x,-t,t)-np.clip(x,-2*t,2*t)
 def grad(v,l):return v[l+1]-v[l]
 dr=shifts(r);dz=shifts(z);dp=shifts(p)
 DC=np.ones_like(r);yy,xx=np.indices(r.shape[1:]);border=(yy==0)|(xx==0)
 mean=r.mean((1,2),keepdims=True);hfx=np.where((xx+yy)%2,1,-1)
 # No learned model in the direction test. Last two use only signs of the local residual.
 return [r,DC,r-mean,DC*hfx,grad(dr,2),grad(dr,0),sum(dr),DC*border,sum(map(pulse,dr)),sum(map(pulse,dz)),sum(dz),sum(dp),p-p.mean((1,2),keepdims=True),r-sum(map(pulse,dz)),np.sign(r)*np.minimum(abs(r),t),np.sign(r)],lam,t
def scanone(i):
 out0=[];m=point(i)
 for a,p,r,q,pre,e,f in fields(m):
  arrays,lam,t=derivative(a,p,r,q)
  scores=[]
  for v in arrays:
   v=v.astype(float);cross=lambda x:np.einsum('ijk,ijk->i',v,x)
   n=cross(v);norm=np.sqrt(np.maximum(n*lam,1.e-10))
   scores.append(np.stack([n,cross(pre)/norm,cross(e)/norm,cross(f)/norm],1))
  U=np.array(scores).transpose(1,0,2)
  h=np.c_[a[:,[0,3,4,5,6,7,8,11,15,16]],(q!=0).sum((1,2)),(abs(q)>1).sum((1,2)),t[:,0,0],np.max(abs(r),axis=(1,2))]
  out0.append((h,U))
 h,v=[np.concatenate(t)for t in zip(*out0)];assert len(h)==int(m['tu'])
 np.savez_compressed(cache/f'pilot{i}.npz',h=h.astype('i4'),v=v.astype('f4'))
 return i,len(h)
if __name__=='__main__':
 ii=ids('learn','select')if 'all'not in sys.argv else ids()
 with ProcessPoolExecutor(3)as ex:
  for s in ex.map(scanone,ii):print(s,flush=True)
