from array13 import *
import sys
lib=ct.CDLL(str(root/'lab/lift.so'));solve=lib.solve;solve.restype=None
def core(b,g=0,proj=1,width=0,shape=0,term=0,cut=0,trust=0.,span=4,fixed=None,trace=False,head=None):
 z=np.empty((len(b.l),22),'f8')
 x=np.full((len(b.o),2),-1,'i4')if trace else None
 if head is None:head=np.full(len(b.l),-1,'i4')
 if fixed is None:fixed=int(b.view>0)
 solve(len(z),*b.args,fixed,int(g),int(proj),int(width),int(shape),int(term),int(cut),ct.c_double(trust),int(span),ct.c_void_p(z.ctypes.data),None if x is None else ct.c_void_p(x.ctypes.data),ct.c_void_p(head.ctypes.data))
 assert np.all(z[:,:8].min(1)<1e32)
 return (z,x) if trace else z
def gains(b,ref,z):
 q=np.arange(len(z));idx=ref[:,16].astype(int);win=z[:,16].astype(int);a=ref[q,idx]-z[q,win];r=ref[q,8+idx]-z[q,8+win]
 return {k:pct(b.i,v.sum())for k,v in dict(gain=a,rate=r,dist=a-r,first=a*(b.p==0),later=a*(b.p!=0),small=a*(b.l<16),large=a*(b.l>=16),dense=a*(b.l>=64),gplus=np.maximum(a,0),gminus=np.minimum(a,0)).items()}
def pilot(i):
 dd=[];bb=Batch(i);orig=core(bb);a=orig[:,:8].min(1)
 for g in range(1,21):
  for form in ([5,4] if g not in (14,15)else [5 if g==14 else 1]):
   z=core(bb,g,form,32)
   dd.append(dict(i=i,g=g,read=form,**gains(bb,orig,z)))
 return dd
if __name__=='__main__':
 ii=[0,1,2,3,6,7,8,9,10,11,12,13,14] if 'quick' in sys.argv else list(range(4))+ids('learn')
 with ProcessPoolExecutor(4)as ex:t=list(ex.map(pilot,ii))
 write('lift',sum(t,[]))
 for q in zip(*t):
  print(q[0]['g'],q[0]['read'],*(np.round([np.mean([r[k]for r in t0])for k in ['gain','rate','small','large']],5) for t0 in (q[:4],q[4:])),flush=True)
