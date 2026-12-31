from certificate import lib,ptr,P0,groups,points,sheet,cache,Fraction,ct,ci,pp,np,ProcessPoolExecutor,save,read,out
M=len(P0)+1
from pathlib import Path as P
def exam(key):
 label,c=key;ii=groups[label];info=points();proof=np.load(cache/f'witness_{label}_{c}.npz')
 mu=proof['mu'];a=proof['chosen'];prices=np.load(cache.parent/'data'/'rate.npy');assert prices.flags.c_contiguous
 cells=[];tax=Fraction(0);base=0;denom=[];score=0;numeric=0
 for i in ii:
  h,p,_=sheet(i);sel=h[:,4]==c;h=h[sel];p=p[sel];n=len(h)
  d=10000*len(ii)*int(info[i-6]['whole_bits']);denom.append(d)
  right=np.zeros((M,4),'i8')
  q=mu[base:base+n];base+=n;tax+=Fraction(int(q.sum()),d)
  for idx in range(0,n,156):
   z=slice(idx,idx+156);raw=np.empty((len(h[z]),M,4))
   lib.independent(len(raw),*ptr(h[z],p[z],prices),M-1,*ptr(P0,raw))
   g=raw[:,0].min(1)[:,None,None]-raw
   top=g[:,a,np.arange(4)].max(1);score+=top.sum()*1e6/d
   assert top.min()>-1999
   gain=np.ceil(1e6*np.maximum(-1e5,g)).astype('i8')+1
   right+=np.maximum(gain-q[z,None,None],0).sum(0)
   numeric+=g.size
  cells.append(right)
 ub=tax;ix=[]
 for s in range(4):
  vec=[max0 for max0 in [sum(Fraction(int(arr[k,s]),d) for arr,d in zip(cells,denom))for k in range(M)]]
  ix.append(vec.index(max(vec)));ub+=max(vec)
 assert score<=float(ub)+1e-9
 return dict(scope=label,cls=c,tu=base,checked=numeric,policy=' '.join(map(str,a)),bestcols=' '.join(map(str,ix)),achieved=score,tax=float(tax),upper=float(ub),numerator=ub.numerator,denominator=ub.denominator)
if __name__=='__main__':
 import itertools
 with ProcessPoolExecutor(4)as ex:t=list(ex.map(exam,itertools.product(['fit','select','LBheld','RAheld'],[0,1])))
 save('exact_bound',t)
 for l in range(0,8,2):print(t[l]['scope'],sum(r['achieved']for r in t[l:l+2]),sum(r['upper']for r in t[l:l+2]))
