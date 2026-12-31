from base import *
from functools import lru_cache
@lru_cache(None)
def mainrows():
 return [dict(list(r.items())[:10])for r in read(data/'points.csv')]
def row(i):return mainrows()[i]
def bits(i):return int(row(i)['whole_bits'])
def pct(i,v):return 100*v/bits(i)
def split():
 return dict(learn=ids('learn'),select=ids('select'),**{k:v for k,v in groups().items()if k not in ('select','learn')},Q4=list(range(4)),Q2=[4,5],Q6=list(range(6)),L26=ids())
def inp(i):
 tag=f's{i}'if i<6 else f't{i-6}'
 with np.load(data/('evidence.npz'if i<6 else 'cosine.npz'))as g:
  x,o,l,w,s,h,p,I,ty,n=[g[tag+'_'+str(k)]for k in range(10)]
 d=np.ldexp(s.astype(float),-h)
 assert len(o)==len(x)==(l+1).sum() and np.min(d)>=1
 return x,o,l,w,d,p,I,ty,n
def visits(i):
 f=np.load(data/f'audit{i}.npz');m=f['meta'];p=f['pool'].T
 for r in m:
  o,n=map(int,r[10:12]);v=p[o:o+n]
  assert len(v)==n and np.sum(v[:,6]==0)==1
  cost=v[:,7]/r[12]+v[:,8]/32768
  yield r,v,cost
def center(n,d):
 a=np.floor(n*d+.5);b=np.floor((n+1)*d+.5)
 return np.where(n>0,np.floor(a+(63//np.maximum(n,1))*(b-a)/1024),0)
def keys(o,l,u,j):
 a=np.abs(o).clip(0,3);y=np.concatenate(([0],np.cumsum(a)))
 k=l[u]-j;v=np.arange(len(o))+1
 active=y[v+np.minimum(k,4)]-y[v]
 return (np.searchsorted([0,3,15],j)*5+np.searchsorted([0,1,3,7],active))*2+(k==0)
def coords(l):
 u=np.repeat(np.arange(len(l)),l+1);e=np.cumsum(l+1)-1;j=np.arange(len(u))-(e-l)[u]
 return u,e,j
def average(rr,name,keys,values):
 s=split();res=[]
 for group,is0 in s.items():
  q={}
  for t in rr:
   if t['i']not in is0:continue
   key=tuple(t[k]for k in keys)
   if key not in q:q[key]=dict(split=group,**{k:t[k] for k in keys},points=0,**{v:0. for v in values})
   a=q[key];a['points']+=1
   for v in values:a[v]+=float(t[v])
  for a in q.values():
   assert a['points']==len(is0)
   for v in values:a[v]/=a['points']
   res.append(a)
 write(name,res);return res
