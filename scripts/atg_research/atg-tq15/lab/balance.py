"""Pair length conditioning under preserved total Kraft mass. Fractional shadow only."""
from near import *
def gain(delta,l,r):
 # Adaptive allocation is not used: just compare hypothetical two-leaf budgets.
 # Cheap branch price 0, initially costly branch price delta. Distortions l and r.
 c=np.log2(1+np.exp2(-delta))
 yr=np.minimum(l,r+delta)
 exact=yr-np.minimum(l,r)-1+c
 integer=yr-np.minimum(l,r)-np.where(delta>1.e-12,1,0)
 return exact,integer
def one(i):
 b=Panel(i);z=np.load(data/f'paired{i}.npz')['match'].T;z=z[b.f[z[:,-1]]<=3]
 v,t,h,lo,x,y,X,Y,q=z.T;orig=b.off[v]
 r=(b.R[q]-b.R[orig])/32768.
 d=(b.D[q]-b.D[orig])/b.lam[v]
 diff=abs(r);expensive=np.where(r>=0,d,-d)
 act,integer=gain(diff,np.zeros(len(diff)),expensive)
 assert np.all(act<=np.maximum(0,diff)+1.e-8)
 g0=b.J[b.choose((b.f<=3)&b.same&b.local)]
 # Compare also to the other unmodified candidates that remain after swapping this pair.
 # With no third-word cost available for some entries this upper offers a free switch.
 edge=np.maximum(0,-d-r)+act-g0[v]
 pe=np.maximum(0,-d-r)+integer-g0[v]
 rows=[]
 for cap in thresholds:
  unique=(x*y==0)!=(X*Y==0)
  for key,k in [('any',np.ones(len(v),bool)),('single',abs(x)+abs(y)==1),('k',unique),('inside',(b.L[q]==b.L[orig])&(h<b.L[q]))]:
   z0=k&(diff<=cap)
   def top(a):
    f=np.zeros(len(b.t));np.maximum.at(f,v[z0],a[z0]);return b.pc(f)
   nv=sum(z0);w=b.w[v][z0]
   rows.append(dict(i=i,key=key,cap=cap,rows=nv,effective=w.sum(),tus=len(np.unique(t[z0])),ties=int(np.sum(z0&(r==0))),positive=int(np.sum(z0&(act>1e-10))),oracle=top(act),room=top(edge),whole=top(pe),meanPair=np.average(act[z0],weights=w)if nv else 0.))
 return rows
if __name__=='__main__':
 t=[one(i)for i in range(6)];write('balance',sum(t,[]))
 for u in zip(*t):
  if u[0]['key']=='any':print(u[0]['cap'],sum(z['rows']for z in u),sum(z['positive']for z in u),np.mean([[v[k]for k in ['room','whole','meanPair']]for v in u],0).round(6))
