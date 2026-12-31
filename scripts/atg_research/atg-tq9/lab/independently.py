"""Independent finite enumeration, using only scalar Python arithmetic, and price checks."""
from report import *
from gscore import gconfig
def labels(x,scale,kind,first):
 z=x*scale
 offset,threshold=[(1.5,1.5),(1.25,1.75)][kind]
 k=max(1,int(z-offset))
 active=[n for n in ([1,2]if z<threshold else list(range(k,k+4)))]
 return [list(set(([0]if not first else [])+[(n+1)//2 for n in active if n%2==a]))for a in range(2)]
def exhaustive(b,k,conf,turn,bound=False):
 start=int(b.e[k]);stop=start-int(b.l[k]);step=float(b.d[k]);w=float(b.w[k]);width=float(b.q[k])
 count=0
 def dfs(j,s,total):
  nonlocal count
  if j<stop: count+=1;return total
  fees=b.occ[80*s+b.k[j]];p=s%2;x=abs(float(b.x[j]))
  if bound:
   ms=range(1 if j==start else 0,max(18,int(x/step/2)+12))
  else:ms=labels(x,width,turn>0,j==start)[p]
  v=[]
  for m in ms:
   n=0 if m==0 else 2*m-p
   par=conf.get('par',())
   if j==start:par=conf.get('launch',par)
   elif j==stop and 'dc'in conf:par=conf['dc'][s]
   t=(63//n if n else 0)+(int(par[n-1])if n and n<=len(par)else 0)
   d0,d1=map(lambda a:int(a*step+.5),[n,n+1])
   y=min(32767,max(0,((1024-t)*d0+t*d1)//1024))
   r=fees[min(m,15)]+max(0.,2*np.log2(max(m,1)/15))
   a=(s//2)^(m&1);d=s%2
   if j==stop+1:
    if turn in (1,2) and not a:d=0
    if turn==3 and not a:d=d^(m&1)
   v.append(dfs(j-1,a+2*d,total+(x-y)**2*w+r))
  return min(v)
 g=dfs(start,0,0)
 return g,count
def run():
 rg=np.random.default_rng(2329);count=nc=wide=wc=0
 for i in [0,1,2,5,11,19,24,31]:
  b=Batch(i)
  for turn,conf in enumerate([D0,A,MAIN,{}]):
   for bit in [0,1]:
    if turn==3:conf=gconfig(2,bit)
    y=b.solve(**conf,rate='occ',trace=True)[0]
    for l in range(6):
     ix=np.where((b.l==l)&(b.I==bit))[0];rg.shuffle(ix)
     for q in ix[:5]:
      v,n=exhaustive(b,q,conf,turn);count+=n;nc+=1
      assert abs(y[q,0]-v)<1e-6,(i,q,v,y[q,0])
   if turn<3:
    y=b.solve(**replace(conf,style=0),rate='occ')[:,0]
    for l in range(3):
     ix=np.where((b.l==l)&(abs(b.x[b.e])<10*b.d))[0];rg.shuffle(ix)
     for q in ix[:2]:
      v,n=exhaustive(b,q,conf,turn,True);wide+=n;wc+=1
      assert abs(y[q]-v)<1e-6,(i,q,v,y[q])
 print('Enumeration',nc,count,wc,wide)
 gs=list(graphs());assert len(gs)==36 and sum(g['full']for g in gs)==12
 for g in gs:
  a=tf(g['g'])
  for s in range(4):
   t=s
   for _ in range(16):t=a[0,t]
   assert s==t
 r=np.load(B/'exact.npy').reshape(4,80,16)
 assert np.allclose(np.exp2(-r[:,::2,0])+2*np.exp2(-r[:,::2,1:]).sum(2),1.)
 assert np.allclose(2*np.exp2(-r[:,1::2,1:]).sum(2),1.)
 assert np.array_equal(r[0],r[2])
 print('normalized through tail category, 36 maps, 144 skip checks, OK')
if __name__=='__main__':run()
