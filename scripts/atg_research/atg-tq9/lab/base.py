import csv,os,json,itertools as it,hashlib
from pathlib import Path as P
from functools import lru_cache
import numpy as np
R=P(__file__).resolve().parents[1]; B=R/'data'; T=R/'tables';T.mkdir(exist_ok=True)
def read(p):
 with open(p,encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def write(k,t):
 with open(T/(k+'.csv'),'w')as f:
  a=csv.DictWriter(f,fieldnames=list(t[0]),lineterminator='\n');a.writeheader();a.writerows(t)
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
rows=[dict(list(q.items())[:9]) for q in read(B/'points.csv')]
def ids(*roles):return [i for i,q in enumerate(rows) if q['role']in roles]
def inp(i):
 k='s'+str(i) if i<6 else 't'+str(i-6)
 with np.load(B/('evidence.npz'if i<6 else 'cosine.npz'),allow_pickle=False)as f:return tuple(f[k+'_'+str(j)]for j in range(10))
def tf(g):return np.array([int(x) for x in g],np.int32).reshape(2,4)
C='02131302'
def graphs():
 for z in it.permutations(range(4)):
  if z[0]!=0 or any(z[z[i]]!=i for i in range(4)):continue
  for o in it.permutations(range(4)):
   if any(a==b for a,b in zip(z,o)):continue
   g=''.join(map(str,z+o));r={0};part=[0,1,0,1]
   for _ in range(3):
    r|={t[s]for s in r for t in(z,o)}
    v=[(part[s],part[z[s]],part[o[s]]) for s in range(4)]
    part=[v.index(x)for x in v]
   h=[0,3,2,1];g2=''.join(str(h[t[h[i]]])for t in(z,o)for i in range(4))
   yield dict(g=g,reachable=len(r),classes=len(set(part)),canonical=min(g,g2),full=int(len(r)==len(set(part))==4 and g<=g2))
def props(i):
 x,o,l,w,s,h,p,I,ty,n=inp(i);u=np.repeat(np.arange(len(l)),l+1);e=np.cumsum(l+1)-1;j=np.arange(len(x))-(e-l)[u];k=l[u]-j
 d=np.ldexp(s.astype(float),-h)
 assert len(x)==len(o)==e[-1]+1 and np.all(o[e]!=0) and np.all(w>0)
 return x,o,l,w,s,h,p,I,ty,n,u,e,j,k,d
def keys(o,u,j,k,n,I):
 # four previously visited positions of THIS block, clipped activity; no current level leaks.
 a=np.abs(o).clip(0,3);y=np.concatenate(([0],np.cumsum(a)))
 v=np.arange(len(o))+1
 active=y[v+np.minimum(k,4)]-y[v]
 # population classes 0,1,2..3,4..7,8+
 return ((I[u].astype(int)*4+np.searchsorted([0,3,15],j))*5+np.searchsorted([0,1,3,7],active))*2+(k==0)
def learnRates():
 cnt=np.zeros((80,16),float)
 for i in ids('learn'):
  x,o,l,w,s,h,p,I,ty,n,u,e,j,k,d=props(i);q=keys(o,u,j,k,n,I)
  np.add.at(cnt,(q,np.minimum(15,np.abs(o))),1)
 # smoothed occurrence and conditional cost of magnitude, sign included
 agg=cnt.sum(0)+1;tail=agg[1:]/agg[1:].sum()
 nz=cnt[:,1:].sum(1); pen=np.clip(1+np.log2((cnt[:,0]+12)/(nz+12)),.25,6.5)
 pen[1::2]=1
 pm=(cnt[:,1:]+128*tail)/(nz+128)[:,None]
 r=np.zeros_like(cnt);r[:,1:]=pen[:,None]-np.log2(pm)
 # keep monotone marginal cost beyond level 1, pooled tails
 r[:,1:]=np.maximum.accumulate(r[:,1:],1)
 np.save(B/'rates.npy',r)
 write('price',[dict(key=j,count=int(cnt[j].sum()),**{'m'+str(m):round(r[j,m],7) for m in range(1,16)})for j in range(80)])
if __name__=='__main__':
 gs=list(graphs());write('graphs',gs);print(len(gs),sum(t['full']for t in gs),[t for t in gs if t['g']==C])
 learnRates()
 for i in ids('learn'):
  x,o,l,w,s,h,p,I,ty,n,u,e,j,k,d=props(i);print(i,len(x),len(l),np.round(np.percentile(w*d*d,[10,50,90]),3),np.round(np.quantile(abs(x)/d[u],[.5,.9,.99,1]),2),np.mean(o==0).round(3))
