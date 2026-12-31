from ledger import *
from extra import grid
def get(i):
 z=np.load(data/f'paired{i}.npz')['match'].T
 b=Panel(i);z=z[b.f[z[:,8]]<=3];v,t,h,l,x,y,X,Y,q=z.T;ix=b.off[v]
 r=(b.R[q]-b.R[ix])/32768.
 d=(b.D[q]-b.D[ix])/b.lam[v]
 return b,z,d,r
def run(i):
 b,z,d,r=get(i);v,t,h,l,x,y,X,Y,q=z.T;ix=b.off[v]
 group=(h//4==l//4)&(b.L[ix]//4>h//4)&(b.L[q]==b.L[ix])
 ax=(x*y==0);ax1=X*Y==0
 n=abs(x)+abs(y)
 gain=np.abs(d-r)/2-np.abs(d+r)/2 # swap lowers existing minimum iff d*r<0
 # check sign: min(0,d+r)-min(d,r)
 assert np.allclose(gain,np.minimum(d+r,0)-np.minimum(r,d))
 rows=[]
 for name,cond in [('any',q>=0),('old',b.f[q]<=3),('stay',group),('m1',n==1),('m2',n==2),('K',ax!=ax1),('split',ax&~ax1),('join',~ax&ax1),('interior',group&(n==2)),('switch',group&(ax!=ax1)),('head',b.L[q]!=b.L[ix]),('long',n>=3)]:
  sel=cond
  def amount(y):return b.factor*np.sum(b.w[v]*sel*y)
  def pick(a):
   val=np.zeros(len(b.t));np.maximum.at(val,v[sel],a[sel]);return b.pc(val)
  if not sel.any():continue
  rows.append(dict(i=i,tag=name,obs=int(sel.sum()),tu=len(set(t[sel])),support=np.mean((ax!=ax1)[sel]),D=np.median(abs(d[sel])),R=np.median(abs(r[sel])),J=np.median(abs(d[sel]+r[sel])),before=pick(-d-r),swap=amount(gain),fav=np.mean(gain[sel]>0),min=amount(np.minimum(gain,0)),max=amount(np.maximum(gain,0)),choose=pick(gain),f1=pick(gain-1),f2=pick(gain-2),f4=pick(gain-4)))
 return rows
if __name__=='__main__':
 r=[run(i)for i in (range(6)if 'all'in sys.argv else range(4))]
 write('pairs',sum(r,[]))
 for k in dict.fromkeys(y['tag']for q in r for y in q):
  t=[y for q in r for y in q if y['tag']==k]
  print(k,sum(x['obs']for x in t),np.round(np.mean([[x[v]for v in ['D','R','J','before','swap','fav','choose','f2','f4']]for x in t],0),3))
