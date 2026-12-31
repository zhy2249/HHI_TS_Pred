"""Finite action certificates for a shared transform bank. Uses only numeric arrays."""
from validate import *
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
M=1+len(P0)
def pack(ii,c):
 size=0;z=[];w=[]
 for i in ii:
  h,p,o=sheet(i);g=h[:,4]==c;z.append((h[g],p[g]))
  w.extend([1e-4/int(points()[i-6]['whole_bits'])/len(ii)]*int(g.sum()))
  size+=g.sum()
 V=np.empty((4,int(size),M),'i4');k=0
 for h,p in z:
  for start in range(0,len(h),256):
   a=exits(h[start:start+256],p[start:start+256]);g=a[:,0].min(1)[:,None,None]-a
   # Do not clip the upper side. Raising very negative scores preserves an upper bound.
   assert g.max()<2000 and len(a)==len(g)
   V[:,k:k+len(g)]=np.rint(g.clip(-2000)*1e6).astype('i4').transpose(2,0,1);k+=len(g)
 assert k==size
 return V,np.array(w)
def maxplus(v,t,w):
 # Weighted positive part in integer score units (accumulate in double).
 out=np.zeros(M)
 for j in range(0,len(w),1200):
  s=slice(j,j+1200)
  out+=np.maximum(v[s].astype('i8')-t[s,None],0).T@w[s]
 return out
def chosen(v,a):
 return np.column_stack([z[:,i]for z,i in zip(v,a)]).astype('i8')
def primal(v,w):
 a=[0]*4
 for loop in range(4):
  prior=a.copy()
  for s in range(4):
   u=chosen(v,a);R=np.delete(u,s,1).max(1)
   g=maxplus(v[s],R,w);idx=int(g.argmax())
   if g[idx]>g[a[s]]+1.e-12:a[s]=idx
  if a==prior:break
 return a
def one(key):
 label,c=key;ii=groups[label]
 v,w=pack(ii,c);a=primal(v,w)
 u=chosen(v,a);winner=u.argmax(1);B=np.sort(u,1)
 hi=B[:,3];lo=np.maximum(B[:,2],-100000000);assert np.all(hi>=lo)
 delta=hi-lo;lower=hi@w
 t=lo+delta//2;obs=[];active=set();best=np.inf
 # Polyak/subgradient projections inside the interval between the two largest scores.
 for it in range(10):
  z=[];stop=True
  for s in range(4):
   f=maxplus(v[s],t,w);z.append(f.max())
   if f.max()>f[a[s]]+1e-11:
    stop=False
    for j in np.argsort(-f)[:8]:
     if f[j]-f[a[s]]>1e-12:active.add((s,int(j)))
  ub=t@w+sum(z)
  if ub<best:best=ub;witness=t.copy()
  obs.append(dict(scope=label,cls=c,iteration=it,gain=lower,upper=ub,excess=ub-lower,checks=len(active)))
  if stop:break
  for rep in range(9):
   for s,k in sorted(active):
    # Constraint value and a subgradient, projected onto active coordinate directions
    h=v[s,:,k].astype('i8');same=(winner==s)
    b=np.maximum(0,h-t)-np.where(same,hi-t,0)
    value=b@w
    if value<1.e-11:continue
    g=same.astype('i8')-(h>t)
    g[((g>0)&(t==lo))|((g<0)&(t==hi))]=0
    den=(abs(g)*w).sum()
    if den<=0:continue
    t=np.clip(t-int(np.ceil(1.25*value/den))*g,lo,hi)
 # Check every entry and sum exactly by case with rational units.
 tax=Fraction(0);weight_data=[[]for _ in range(4)];off=0;pr=Fraction(0);denoms=[]
 for i in ii:
  h=sheet(i)[0];n=int((h[:,4]==c).sum());den=10000*int(points()[i-6]['whole_bits'])*len(ii)
  end=off+n;sl=slice(off,end);denoms.append(den)
  tax+=Fraction(int(witness[sl].sum()),den)
  pr+=Fraction(int(hi[sl].sum()),den)
  for s in range(4):
   d0=np.zeros(M,'i8')
   for j in range(off,end,512):
    sel=slice(j,min(j+512,end));d0+=np.maximum(v[s,sel].astype('i8')-witness[sel,None],0).sum(0)
   weight_data[s].append(d0)
  off=end
 assert off==len(t)
 val=tax;mx=[]
 for s in range(4):
  q=[sum(Fraction(int(x),d)for x,d in zip(vv,denoms))for vv in zip(*weight_data[s])]
  val+=max(q);mx.append(q.index(max(q)))
 assert abs(float(val)-best)<1.e-9 and val>=pr
 # Compare with the unrounded objective, excluding any infeasibly clipped action.
 lower0=0.;feet=[]
 for i in ii:
  h,p,o=sheet(i);m=h[:,4]==c;ht=h[m];pt=p[m]
  tx=np.vstack([[0,1,0],P0])[a].astype('i4')
  q=exits(ht,pt,tx)
  ct=q[:,np.arange(1,5),np.arange(4)].min(1)
  assert np.all(ct-q[:,0].min(1)<1999.)
  score=(q[:,0].min(1)-ct).sum()*100/int(points()[i-6]['whole_bits']);lower0+=score/len(ii)
  feet.append(dict(scope=label,i=i,cls=c,gain=score))
 padding=0.5*w.sum()
 assert lower0<=float(val)+padding+1e-10
 np.savez_compressed(cache/f'witness_{label}_{c}.npz',mu=witness,chosen=a,maxima=mx)
 rec=dict(scope=label,cls=c,tu=len(w),assignment=' '.join(map(str,a)),attained=lower0,integerAttained=float(pr),integerUpper=float(val),exact=val==pr,extra=padding,ceiling=float(val)+padding,iters=len(obs),gap=float(val)+padding-lower0)
 print(rec,flush=True)
 return rec,obs,feet
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(one,it.product(['fit','select','LBheld','RAheld'],[0,1])))
 for k,t in zip(['primal','steps','attained'],zip(*r)):save(k,list(t)if k=='primal'else sum(t,[]))
