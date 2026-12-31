"""Finite, joint price optimization, including a certificate from a pointwise upper relaxation."""
from bound import *
import sys
class Search:
 def __init__(self,P):
  self.n,self.k,self.width=P.shape
  self.visits=0;self.leaves=0;self.skipped=0
  self.best=-1e15;self.answer=None;self.proven=-1e15
  self.base=P.min(2).max(1)
  self.free=P.max((1,2)).sum()
  assert np.all(np.isfinite(self.base))
  y=np.maximum(0,P-self.base[:,None,None])
  active=(y.max(2)>0).sum(1)
  self.single=y[active==1].sum(0);self.amb=int(np.sum(active>1))
  self.y=y[active>1].copy()
  self.occ=active
  self.uniform=P.max(1).sum(0).max()
  self.initial=self.base.sum()+y.sum(0).max(1).sum()
 def score(self,pat):
  return self.base.sum()+self.single[np.arange(self.k),pat].sum()+self.y[:,np.arange(self.k),pat].max(1).sum()
 def solve(self):
  self.best=self.score(np.zeros(self.k,int));self.answer=np.zeros(self.k,int)
  self.walk(tuple(range(self.k)),self.base.sum(),np.zeros(self.amb),np.zeros(self.k,int))
  v=self.score(self.answer)
  assert abs(v-self.best)<1e-8 and self.leaves+self.skipped==self.width**self.k
  assert self.initial+1e-8>=v and self.uniform<=v+1e-8 and self.proven<v+1e-8
  return self.answer
 def walk(self,js,base,current,pat):
  self.visits+=1
  if not js:
   self.leaves+=1
   if base+current.sum()>self.best+1e-12:
    self.best=base+current.sum();self.answer=pat.copy()
   return
  # fixed and already guaranteed active contributions; charge each possible remaining improvement only once per tag
  val=base+current.sum()
  g=[];s=[]
  for t in js:
   delta=np.maximum(0,self.y[:,t,:]-current[:,None])
   w=self.single[t]+delta.sum(0)
   g.append(w);val+=max(w);s.append(delta.max(1).sum())
  if val<=self.best+1e-12:
   self.skipped+=self.width**len(js)
   self.proven=max(self.proven,val);return
  for j,t in enumerate(js):pat[t]=int(g[j].argmax())
  z=self.score(pat)
  if z>self.best+1e-12:self.best=z;self.answer=pat.copy()
  a=int(np.argmax(s));t=js[a];q=js[:a]+js[a+1:]
  for h in np.argsort(-g[a],kind='stable'):
   top=val-max(g[a])+g[a][h]
   if top<=self.best+1e-12:
    self.skipped+=self.width**len(q);self.proven=max(self.proven,top);continue
   pat[t]=h
   self.walk(q,base+self.single[t,h],np.maximum(current,self.y[:,t,h]),pat)
def stacked(tag,obs,labels=range(7),group=0,pool='all'):
 res=[]
 for i in obs:
  b=Bank(i,pool=pool)
  g=codes(b)[tag];n={'S':4,'C':8,'A':8,'T':8,'K':8,'E':1,'O':4}[tag]
  z=np.full((b.n,n,len(labels)),-1e8)
  np.maximum.at(z,(b.own,g),b.inc[:,labels]*100/bits(i))
  res.append((z,context(b,group)[b.start]))
 return tuple(map(np.concatenate,zip(*res)))
def fit(tag,obs,labels=range(7),band=0,pool='all',cache0=None):
 if cache0 is None:v,u=stacked(tag,obs,labels,band,pool)
 else:v,u=cache0
 ids=np.array(list(labels));ix=np.unique(u);r=[];table=np.zeros((max(ix)+1,v.shape[1]),'i4')
 for cell in ix:
  y=v[u==cell]/len(obs)
  b=Search(y);pat=ids[b.solve()]
  table[cell]=pat
  r.append(dict(tag=tag,level=band,pool=pool,actions='-'.join(map(str,modes[ids])),train=''.join(map(str,obs)),cell=cell,words=len(y),active=int(np.sum(b.occ>=1)),single=int(np.sum(b.occ==1)),joint=b.amb,states=b.k,programs=b.width**b.k,visited=b.visits,leaves=b.leaves,pruned=b.skipped,upper=b.initial,best=b.best,uniform=b.uniform,free=b.free,map='-'.join(map(str,modes[pat]))))
 return r,table
def benchmark(tag):
 v=[];t=[];obs=list(range(4))
 for band in (0,1,2):
  P,C=stacked(tag,obs,group=band)
  counts=np.cumsum([0]+[Bank(i).n for i in range(4)])
  idx=np.repeat(np.arange(4),np.diff(counts))
  for fold in [[0],[1],[2],[3],[0,1],[2,3],[0,2],[1,3],obs]:
   ok=np.isin(idx,fold);fitrows,table=fit(tag,fold,band=band,cache0=(P[ok],C[ok]));v+=fitrows
   for i in obs:
    ix=(idx==i);z=P[ix];c=C[ix]
    table0=np.vstack([table,np.zeros((1,P.shape[1]),int)])
    a=table0[np.minimum(c,len(table))]
    gain=np.take_along_axis(z,a[:,:,None],axis=2)[:,:,0].max(1).sum()
    t.append(dict(i=i,tag=tag,band=band,train=''.join(map(str,fold)),included=int(i in fold),gain=gain))
  print(tag,band,'shared/own/x-title/x-qp',np.round([np.mean([q['gain']for q in t if q['band']==band and q['train']in ids0 and q['included']==inside])for ids0,inside in [(['0123'],1),(['0','1','2','3'],1),(['01','23'],0),(['02','13'],0)]],6),flush=True)
 return v,t
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(benchmark,['E','S','C','A','T','K','O']))
 write('cert',sum([v[0]for v in r],[]));write('fit',sum([v[1]for v in r],[]))
