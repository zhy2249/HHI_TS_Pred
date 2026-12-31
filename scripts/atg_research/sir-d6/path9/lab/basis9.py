from fair9 import *
import palette9
def joint():
 tag='D16_6_6';src=(work9/(tag+'.int')).read_bytes()
 raw=src[:110088]
 a=np.frombuffer(raw,np.uint8,count=N//2)
 gate=np.stack((a&15,a>>4),axis=1).reshape(-1)
 bias=np.frombuffer(raw,np.int8,offset=N//2+K//2+16*K,count=N).astype(int)
 assert min(bias)>=-127 and max(bias)<=127
 param=lambda:(levels[gate],bias)
 palette9.param9=param
 h=sum(np.fromfile(work9/(tag+str(i)+'.gram'),np.float64).reshape(2,N,5) for i in range(2))
 assert np.all(np.isfinite(h))and h[1,:,0].min()>=-1e-12
 unweighted=np.zeros_like(h[0]);unweighted[:,0]=unweighted[:,2]=1
 print([round(t[:,0].sum())for t in h])
 choices=[]
 def emit(name,gg,b,new):
  assert len(b)==len(gg)==N and max(gg)<=14
  rebuilt=bytes((gg[::2]+16*gg[1::2]).astype(np.uint8))+src[N//2:N//2+K//2+K*16]+np.int8(b).tobytes()+src[N//2+K//2+K*16+N:]
  assert len(rebuilt)==len(src)
  with (work9/(name+'.int')).open('wb')as f:f.write(rebuilt);f.flush();os.fsync(f.fileno())
  z=dict(tag=name,stored=new,changed=int(((b!=bias)|(gg!=gate)).sum()),train=costmap(*param(),levels[gg],b,[h[1]]))
  print(name,new,round(z['train']),z['changed'],flush=True)
  choices.append(z)
 emit('D6exact',gate,bias,3*N//2)
 for k in (16,64,256):
  targets=[loss(z,prior=.001)for z in (unweighted,*h)]
  starts=[allocate(target,k,4)[0]for target in targets]
  for idx,x in enumerate(targets):
   err,pick,sel,code=match(x,k,starts,10)
   name='D6_'+str(k)+'_'+str(idx)
   write(name,ag[sel],ug[sel],code)
   emit(name,np.searchsorted(levels,ag[sel][code]),ug[sel][code],(work9/(name+'.pal')).stat().st_size)
 for idx,H in enumerate((unweighted,*h)):
  # Exact minimization for 16 ordered scalar cells in one coordinate.
  mass=H[:,0]*(1-levels[gate]/256.)**2
  mass=mass+mass.mean()*.001
  bins=np.arange(-127,128);n=len(bins)
  f=np.bincount(bias+127,weights=mass,minlength=n)
  def intervals(w):
   s=np.r_[0.,np.cumsum(w)]
   return s[1:][None,:]-s[:-1,None]
  g=intervals(f)
  b=intervals(f*bins);c=intervals(f*bins*bins)
  centers=np.clip(np.rint(b/np.maximum(1e-12,g)),-127,127).astype(int)
  cost=c-2*centers*b+centers**2*g;cost[np.tril_indices(n,-1)]=np.inf
  score=np.r_[0.,np.full(n,np.inf)];back=[]
  for k in range(16):
   trial=cost+score[:-1,None];back.append(np.argmin(trial,axis=0));score=np.r_[np.inf,np.min(trial,axis=0)]
  levels0=[];p=n-1
  for r in back[::-1]:
   j=r[p];levels0.append(centers[j,p]);p=j-1
  assert p==-1
  centers=np.array(levels0[::-1])
  u=np.argmin(abs(bias[:,None]-centers[None,:]),axis=1)
  code=np.uint8(16*gate+u)
  name='D6_shift_'+str(idx)
  out=work9/(name+'.pal')
  with out.open('wb')as f:f.write(centers.astype(np.int8).tobytes()+code.tobytes());f.flush();os.fsync(f.fileno())
  emit(name,gate,centers[u],len(code)+16)
 save9('compression',choices)
 put(work9/'joint9.txt',''.join(q['tag']+'\n'for q in choices))
if __name__=='__main__':joint()
