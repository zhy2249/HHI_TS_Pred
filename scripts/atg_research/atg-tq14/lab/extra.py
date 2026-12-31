"""Join only coefficient pairs predicted by a predetermined label change to already archived words."""
from ledger import *
def identity(x):
 y=1469598103934665603
 for t in x[::-1]:y=(y^(int(t)&0xffffffff))*1099511628211&0xffffffffffffffff
 return y
def grid(n):
 return [(n-k,k)for k in range(n)]+[(-k,n-k)for k in range(n)]+[(k-n,-k)for k in range(n)]+[(k,k-n)for k in range(n)]
def one(i):
 q=P(os.environ['Q']);p=q/('m1' if i<4 else 'validation')/row(i)['case']/'paths.csv'
 assert sha(p)==read(data/'inputs_q.csv')[i]['identity_table']
 h=np.loadtxt(p,skiprows=1,delimiter=',',dtype='u8',usecols=(0,25))
 audits=read(q/'materials/detail'/row(i)['case']/'audit.csv')
 b=Panel(i);x,orig,l,w,d,poc,I,ty,n=inp(i);u,e,j=coords(l)
 rec=[];refs=[];seen={};vis={}
 for v in range(len(b.t)):
  t=int(b.t[v]);u0=int(audits[v]['visit']);a,c=np.searchsorted(h[:,0],[u0,u0+1]);start=b.off[v]
  assert c-a==b.count[v];z=h[a:c,1]
  if t not in seen:
   vec=np.zeros(n[t],int);vec[:l[t]+1]=orig[e[t]-l[t]:e[t]+1];seen[t]=(identity(vec),vec)
  tag,vec=seen[t];assert z[0]==tag
  valid=np.where((b.same[start:start+c-a])&(b.M[start:start+c-a]<=2)&(b.local[start:start+c-a])&(b.high[start:start+c-a]<=l[t]))[0]
  if not len(valid):continue
  # generate only *forward* identities for all admissible alternatives, then compare.
  keys=set()
  for j0 in valid:
   j0+=start;lo,hi=int(b.low[j0]),int(b.high[j0])
   if lo==hi or hi-lo!=2:continue
   keys.add((hi,lo))
  if not keys:continue
  ids0={int(z[k]):start+k for k in reversed(valid)}
  for hi,lo in keys:
   x0,y0=vec[hi],vec[lo];r=abs(x0)+abs(y0)
   if r<1 or r>5:continue
   if (t,hi)not in vis:
    pairs=[]
    for A,B in grid(int(r)):
     if A==x0 or B==y0:continue
     alt=vec.copy();alt[hi]=A;alt[lo]=B
     pairs.append((identity(alt),A,B))
    vis[t,hi]=pairs
   for code,A,B in vis[t,hi]:
    if code not in ids0:continue
    k=ids0[code];delta=(A!=0)+(B!=0)-int(x0!=0)-int(y0!=0)
    assert (b.low[k],b.high[k],b.dk[k])==(lo,hi,delta) and b.M[k]==2
    rec.append((v,t,hi,lo,x0,y0,A,B,k))
 z=np.array(rec,dtype='i8').reshape(-1,9)
 np.savez_compressed(data/f'paired{i}.npz',match=z.T)
 return dict(i=i,case=row(i)['case'],rows=len(rec),visits=len(b.t),tu=len(l))
if __name__=='__main__':
 with ProcessPoolExecutor(3)as e:q=list(e.map(one,range(6)))
 write('paired',q,data);print(q)
