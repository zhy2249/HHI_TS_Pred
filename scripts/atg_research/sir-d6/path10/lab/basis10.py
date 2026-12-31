from ten import *
import numpy as np
N=2182*16;K=3056
levels=np.array([0,2,4,8,16,32,64,128,192,224,240,248,252,254,255])
def storebytes(dst,b):
 with dst.with_suffix(dst.suffix+'.tmp').open('wb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 dst.with_suffix(dst.suffix+'.tmp').replace(dst)
def write_palette(src,h):
 gate=np.frombuffer(src,dtype='u1',count=N//2)
 gate=np.stack([gate&15,gate>>4],axis=1).ravel().astype(int)
 bias=np.frombuffer(src,dtype='i1',count=N,offset=N//2+K//2+16*K).astype(int)
 mass=h[:,0]*(1-levels[gate]/256.)**2;mass+=.001*mass.mean()
 bins=np.arange(-127,128);n=len(bins);f=np.bincount(bias+127,weights=mass,minlength=n)
 def integral(x):
  t=np.r_[0.,np.cumsum(x)]
  return t[1:][None,:]-t[:-1,None]
 a=integral(f);b=integral(f*bins);c=integral(f*bins*bins)
 means=np.clip(np.rint(b/np.maximum(a,1e-12)),-127,127).astype(int)
 cost=c-2*means*b+means**2*a;cost[np.tril_indices(n,-1)]=np.inf
 back=[];score=np.r_[0.,np.full(n,np.inf)]
 for k in range(16):
  y=cost+score[:-1,None];back.append(np.argmin(y,axis=0));score=np.r_[np.inf,np.min(y,axis=0)]
 code=[];p=n-1
 for ar in back[::-1]:
  j=ar[p];code.append(means[j,p]);p=j-1
 assert p==-1
 code=np.array(code[::-1]);addr=np.argmin(abs(bias[:,None]-code[None,:]),axis=1)
 return code.astype('i1').tobytes()+(gate*16+addr).astype('u1').tobytes()
def quant(data,w,mode):
 # Loss is computed in the deployed integer coordinates. minClip is the original method.
 if mode==0:
  p=np.maximum(0,np.minimum(7,np.ceil(np.log2(np.maximum(1.,abs(data).max(1)/7))))).astype(int)
  u=np.clip(np.sign(data)*np.floor(abs(data)/(1<<p)[:,None]+.5),-7,7)
 else:
  M=np.broadcast_to(np.eye(16),(K,16,16)) if mode==1 else w
  h=M+np.eye(16)*(np.trace(M,axis1=1,axis2=2)[:,None,None]*.001/16+1e-11)
  best=np.full(K,np.inf);p=np.zeros(K,int);u=np.zeros_like(data)
  for j in range(8):
   g=data/float(1<<j)
   a=np.clip(np.rint(g),-7,7)
   def score():
    v=(a-g)*(1<<j)
    return np.einsum('ni,nij,nj->n',v,h,v)
   loss=score()
   if mode==2:
    for rep in range(4):
     for i in (range(16)if rep%2==0 else reversed(range(16))):
      shift=np.einsum('ni,ni->n',a-g,h[:,i,:])/h[:,i,i]
      a[:,i]=np.clip(np.rint(a[:,i]-shift),-7,7)
    val=score();assert np.max(val-loss)<1e-5;loss=val
   x=loss<best;best[x]=loss[x];p[x]=j;u[x]=a[x]
 err=(1<<p)[:,None]*u-data
 loss=.5*np.einsum('ni,nij,nj->n',err,w,err)*8/np.log(2.)
 row=(u.astype(int)+7).ravel().astype('u1')
 return (p[::2]+16*p[1::2]).astype('u1').tobytes()+(row[::2]+16*row[1::2]).astype('u1').tobytes(),loss,err,p
def matrix10(name):
 tag=str(work10/name)
 w=sum(np.fromfile(tag+str(i)+'.metric',dtype=np.float64).reshape(K,16,16)for i in range(2))
 h=sum(np.fromfile(tag+str(i)+'.gram',dtype=np.float64).reshape(2,N,5)for i in range(2))
 assert np.all(np.isfinite(w))and np.all(np.isfinite(h))and h[1,:,0].min()>-1.e-9
 assert np.linalg.eigvalsh(w).min()>-1e-7 and abs(w-w.transpose(0,2,1)).max()<1e-8
 src=Path(tag+'.int').read_bytes();assert len(src)==112392
 tail=write_palette(src,h[1])+src[-(3072+4224+144*16):]
 data=np.fromfile(tag+'.bin',dtype='f').reshape(-1,16)[:K,:].astype('f8')
 data[:1536]*=1024;data[1536:]*=256/np.log(2.)
 records=[]
 for j in range(3):
  b,loss,err,p=quant(data,w,j)
  code='V'+str(j);dst=work10/(code+'.dat');storebytes(dst,b+tail)
  assert dst.stat().st_size==70504
  records.append(dict(label=code,weighted=loss.sum(),input=loss[:1536].sum(),read=loss[1536:].sum(),squared=(err**2).sum(),worst=abs(err).max(),sha=sha(dst)))
  print(code,round(loss.sum(),4),round((err**2).sum()))
 v=src[N//2:N//2+K//2+K*16]+tail;assert len(v)==94952;storebytes(work10/'V8.dat',v)
 save10('metric_loss',records)
if __name__=='__main__':matrix10(sys.argv[1])

