from validate import *
from fractions import Fraction
lib.independent.argtypes=[ci,pp,pp,pp,ci,pp,pp];lib.independent.restype=None
def calculate(i):
 h,p,o=sheet(i);M=len(P0);b=int(points()[i-6]['whole_bits'])
 cost=np.zeros((2,M+1,4),'i8');tax=np.zeros(2,'i8');err=0;count=0
 for j in range(0,len(h),142):
  x=h[j:j+142];y=p[j:j+142];w=np.empty((len(x),M+1,4))
  lib.independent(len(x),*ptr(x,y,rate),M,*ptr(P0,w))
  v=exits(x,y)
  e=abs(v.clip(max=1.e12)-w.clip(max=1.e12)).max();err=max(err,e)
  count+=w.size;assert e<.5e-6,e
  star=w[:,0].min(1);t=w[:,0].argmin(1)
  # Bounds for computed finite prices only, rounded outwards in microbit units.
  g=np.maximum(star[:,None,None]-w,-1e5)
  alt=g.max(1);alt[np.arange(len(w)),t]=-1.e5
  gap=np.partition(w[:,0],1,axis=1)[:,1]-star
  mu=np.minimum(-.5*gap,alt.max(1)).clip(-100,0)
  q=np.rint(mu*1e6).astype('i8');upper=np.ceil(g*1e6).astype('i8')+1
  for c in (0,1):
   mask=x[:,4]==c;tax[c]+=q[mask].sum()
   cost[c]+=np.maximum(0,upper[mask]-q[mask,None,None]).sum(0)
 np.savez_compressed(cache/f'cert{i}.npz',v=cost,t=tax)
 return dict(i=i,tu=len(h),count=count,error=err,cap=100*(tax.sum()+cost.max(1).sum())/1e6/b)
def aggregate_cert():
 rs=[]
 for name,ii in groups.items():
  z=[np.load(cache/f'cert{i}.npz')for i in ii];u=np.asarray([100/int(points()[i-6]['whole_bits'])/1e6/len(ii)for i in ii])
  total=Fraction(0,1)
  for c in (0,1):
   tax=sum(Fraction(int(q['t'][c]),10000*len(ii)*int(points()[i-6]['whole_bits']))for i,q in zip(ii,z))
   total+=tax
   for t in range(4):
    vals=[q['v'][c,:,t]for q in z];raw=np.einsum('i,ij->j',u,np.stack(vals))
    cand=np.where(raw>=raw.max()-1.e-8)[0]
    bound,plane=max((sum(Fraction(int(v[k]),10000*len(ii)*int(points()[i-6]['whole_bits']))for i,v in zip(ii,vals)),int(k)) for k in cand)
    total+=bound
    rs.append(dict(scope=name,cls=c,terminal=t,plane=plane,tilt=' '.join(map(str,P0[plane-1]if plane else [0,0,0])),tax=float(tax)if t==0 else 0,excess=float(bound)))
  for a in rs[-8:]:a['full']=float(total)
  print(name,float(total),flush=True)
 save('certificate',rs)
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:q=list(ex.map(calculate,range(6,32)))
 save('repeat',q);aggregate_cert()
