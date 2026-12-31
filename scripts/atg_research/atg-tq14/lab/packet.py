from pairs import *
from itertools import chain
def fixture(i):
 b,z,d,r=get(i);v,t,h,l,x,y,X,Y,q=z.T
 x0,o,L,w0,d0,p,I,ty,n=inp(i);u,e,j=coords(L)
 # Precompute all eligible coordinates at each known word. 0=within old last, 1=last-group extension.
 # Distance-two, both in same coefficient group. All raw orientation choices count on the transmitted side.
 def build(m):
  y=np.zeros((len(m),2,3),int)
  for j,v in enumerate(m):
   span=int(np.flatnonzero(v)[-1])
   for hi in range(2,min(len(v),span+3)):
    if hi%16<2:continue
    a=abs(v[hi]);c=abs(v[hi-2]);s=a+c
    if s>2 or not s:continue
    y[j,int(hi>=span),0 if s==1 else 1 if a*c==0 else 2]+=1
  return y
 reps=[]
 for j0,n0 in enumerate(n):
  k=np.zeros(n0,'i4');k[:L[j0]+1]=o[e[j0]-L[j0]:e[j0]+1];reps.append(k)
 masked=[]
 for tt,hi,XX,YY in zip(t,h,X,Y):
  w=reps[tt].copy();w[hi],w[hi-2]=XX,YY
  masked.append(w)
 qual=build(reps);ext=build(masked);assert np.all(h//16==l//16)
 np.savez_compressed(data/f'eligible{i}.npz',a=qual.astype('i2'),b=ext.astype('i2'))
def work(i):
 f=np.load(data/f'eligible{i}.npz');b,z,d,r=get(i);v,t,h,l,x,y,X,Y,q=z.T
 q0=f['a'][b.t];qa=q0[v];qb=f['b']
 m=abs(X)+abs(Y);A=(x*y==0);B=(X*Y==0)
 active=(m==1)|((m==2)&(A!=B))
 same=(h<b.L[q])&(h<b.L[b.off[v]])
 # matched actions can change L only for extension protocol, never beyond the same 4x4 group.
 assert np.all(abs(b.L[b.off[v]][active]-b.L[q][active])<=2)
 def mx(a):
  k=np.full(len(b.t),-1.e12);np.maximum.at(k,v,a);return k
 base=np.maximum(0,mx(-d-r))
 costMenu=[];nw=[]
 for family in ['unit','expand','join','all','both']:
  types={'unit':[2,0,0],'expand':[0,4,0],'join':[0,0,4],'all':[2,4,4],'both':[0,4,4]}[family]
  for loc in ['end','body','full']:
   u=[0,1] if loc=='full'else [int(loc=='end')]
   def count(y):return (y[:,u,:]*np.array(types)[None,None,:]).sum((1,2))
   qa0=count(q0);qb0=count(qb)
   a0=types[0]>0
   take=(m==1)&a0 | ((m==2)&(A!=B))
   a=take&np.where(m==1,True,np.where(A,types[1]>0,types[2]>0))
   e=take&np.where(m==1,True,np.where(B,types[1]>0,types[2]>0))
   la=h>=b.L[b.off[v]];lb=h>=b.L[q]
   if loc=='body':a&=~la;e&=~lb
   if loc=='end':a&=la;e&=lb
   assert np.all(qa0[v][a]>0)and np.all(qb0[e]>0)
   priceA=np.ceil(np.log2(qa0.clip(1)))[v];priceB=np.ceil(np.log2(qb0.clip(1)))
   # one bit at every word with an available list. Trivial branch is the original geometry.
   unmarked=np.maximum(-(qa0>0).astype(int),mx(-d-r-(qb0>0)))
   flagged=np.maximum(mx(np.where(a,-d-priceA-1,-1e15)),mx(np.where(e,-r-priceB-1,-1e15)))
   paid=np.maximum(unmarked,flagged)
   relaxed=np.maximum(base,flagged+1)
   free=np.maximum(base,np.maximum(mx(np.where(a,-d,-1e15)),mx(np.where(e,-r,-1e15))))
   costMenu.append(dict(i=i,family=family,part=loc,base=b.pc(base),free=b.pc(free-base),noFlag=b.pc(relaxed-base),flagLoss=b.pc(base-unmarked),used=b.w@(flagged>unmarked),gain=b.pc(paid-base),positive=b.pc((paid-base).clip(min=0)),first=b.pc((paid-base)*(b.fr==0))))
   # A selector known from the coded word only, thresholded by K and number of addresses.
   for K in (2,4,8,16,32):
    for wh in (1,2,4):
     ta=(qa0>0)&(b.K[b.off]>=K)&(qa0<=4*wh)
     tb=(qb0>0)&(b.K[q]>=K)&(qb0<=4*wh)
     orig=np.maximum(-ta.astype(float),mx(-d-r-tb))
     extra=np.maximum(mx(np.where(a&ta[v],-d-priceA-1,-1e15)),mx(np.where(e&tb,-r-priceB-1,-1e15)))
     best=np.maximum(orig,extra)
     nw.append(dict(i=i,family=family,part=loc,K=K,maxOut=4*wh,net=b.pc(best-base),gain=b.pc(best-orig),cost=b.pc(base-orig),exp=b.w@ta,used=b.w@(extra>orig)))
 return costMenu,nw
if __name__=='__main__':
 if 'init'in sys.argv:
  with ProcessPoolExecutor(3)as ex:list(ex.map(fixture,range(6)))
 with ProcessPoolExecutor(3)as ex:t=list(ex.map(work,range(6)if 'all'in sys.argv else range(4)))
 write('menu',sum([x[0]for x in t],[]));write('gates',sum([x[1]for x in t],[]))
 for a in zip(*[x[0]for x in t]):
  print(a[0]['family'],a[0]['part'],np.round(np.mean([[q[k]for k in ['free','noFlag','flagLoss','gain']]for q in a],0),5))
 for a in sorted(zip(*[x[1]for x in t]),key=lambda a:-np.mean([q['net']for q in a]))[:3]:
  print(a[0]['family'],a[0]['part'],a[0]['K'],a[0]['maxOut'],np.round([q['net']for q in a],5))
