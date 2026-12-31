from eleven import *
import numpy as np,math
DD=128
def records11(part,off):
 for x in tab11('packets_'+part):
  i=x['i'];z=np.fromfile(work11/f'{i}_{off}.cross',dtype='f8').reshape(49,DD+DD*DD+2)
  h=z[:,DD:-2].reshape(49,DD,DD)
  assert z[:,-1].sum()==int(x['n'])
  yield i,z[:,:DD],h+np.tril(h,-1).swapaxes(1,2),z[:,-2]
def population(off):
 G=np.zeros((49,DD));H=np.zeros((49,DD,DD))
 for i,g,h,b in records11('train',off):G+=g;H+=h
 return G,H
def optimize(g,H,reg,init,full):
 # Labels 0 AA, 1 BB, 2 A->B, 3 B->A. Past is named first.
 D=H+np.diag(reg*np.diag(H)+np.mean(np.diag(H))*1e-5+1e-4)
 def fit(ix):
  u=g[ix];vals=np.linalg.solve(D[ix[:,None],ix[None,:]],u)
  return u@vals,vals
 p=np.arange(16)+16*init
 q=np.r_[p,p+64]
 start=fit(q)[0];old=start
 swaps=0
 for turn in range(4):
  count=0
  for k in (range(16) if turn%2==0 else reversed(range(16))):
   ix=q.copy();choice=q
   for m in range(full):
    if q[k]==16*m+k:continue
    ix[k]=16*m+k;ix[k+16]=ix[k]+64
    a,b=fit(ix)
    if a>old+1.e-8:choice=ix.copy();old=a
   if choice is not q:count+=1;q=choice
  swaps+=count
  if count==0:break
 coeff=np.zeros(DD);val,coef=fit(q);coeff[q]=coef
 assert val>=start-1.e-6 and abs(val-old)<1.e-6
 return coeff,(q[:16]//16),val,start,swaps
def unpack(W,labels):
 out=np.zeros((49,2,16),dtype=np.float64)
 for t in range(49):
  k=16*labels[t]+np.arange(16)
  out[t]=W[t,np.stack([k,64+k])]
 return out
def pack(fn,b):
 target=work11/(fn+'.dat')
 if target.exists():assert target.read_bytes()==b,fn
 else:
  with target.open('wb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def gen(off):
 G,H=population(off)
 formulas=[];scans=[];weights=[]
 for n,(choices,penalty)in enumerate([(2,.5),(4,.5),(4,.15),(4,1.)]):
  coeff=[];labels=[]
  for t in range(49):
   chosen=max((optimize(G[t],H[t],penalty,p,choices)for p in [0,1]),key=lambda r:r[2])
   w,b,val,old,swaps=chosen;coeff.append(w);labels.append(b)
   scans.append(dict(off=off,mode=n,task=t,choices=choices,ridge=penalty,score=val,seed=old,swaps=swaps,layout=''.join(map(str,b))))
  weights.append(np.array(coeff))
  b=np.array(labels)
  v=unpack(np.array(coeff),b)
  z=np.clip(np.rint(v*8192.*20/np.log(2.)),-32767,32767).astype('i2')
  # 16 past and 16 query choices, two uint16 masks
  masks=np.zeros((49,2),dtype='u2')
  for j in range(16):
   masks[:,0]|=((b[:,j]==1)|(b[:,j]==3)).astype('u2')<<j
   masks[:,1]|=((b[:,j]==1)|(b[:,j]==2)).astype('u2')<<j
  pack(f'S{off}{n}',z.tobytes()+masks.tobytes())
  formulas.append(dict(off=off,mode=n,choices=choices,ridge=penalty,cross=int((b>=2).sum()),xz=int((b==1).sum()),zz=int((b==0).sum())))
 save11('select'+str(off)+'_fit',scans)
 W=np.stack(weights)
 points=[]
 for i,g,h,loss in records11('select',off):
  f=100./int(co[i]['bits']);a=np.einsum('ktj,tj->k',W,g)*f/math.log(2)
  d=np.einsum('ktj,tjl,ktl->k',W,h,W)*f/math.log(2)
  for n,item in enumerate(formulas):points.append(dict(i=i,cfg=co[i]['cfg'],seq=co[i]['seq'],qp=co[i]['qp'],**item,num=a[n],den=d[n],net=1.25*a[n]-.5*1.25**2*d[n]-f*loss.sum()))
 save11('select'+str(off)+'_points',points)
 agg=report(points,['num','den','net'],list(formulas[0]));save11('select'+str(off)+'_score',agg)
 for r in agg:print(off,r['mode'],r['cfg'],r['cross'],r['xz'],round(r['net'],6))
if __name__=='__main__':
 for k in sys.argv[1:]:gen(int(k))
