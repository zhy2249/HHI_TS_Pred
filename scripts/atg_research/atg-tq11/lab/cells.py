from axes import loadP
from init import *
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import math,itertools
cache=root/'cache';cache.mkdir(exist_ok=True)
def before(d,q):
 # regular syntax budget computed from the decoded dimensions and the prefix only
 N=d['n'].astype(int);first=d['edge']==2
 tu=first.cumsum()-1;idx=np.flatnonzero(first);assert len(idx)==len(q['gx'])
 w=(q['maxX']+1)//2;h=(q['maxY']+1)//2
 lim=(28*(1<<(w+h)))//16
 c=np.r_[0,np.cumsum(N)]
 rem=lim[tu]-(c[:-1]-c[idx[tu]])
 assert np.all(rem>=8)and np.all(rem>=N)
 return rem,tu
def parse(i):
 d=loadL(i);q=loadP(i);rem,tu=before(d,q);edge=d['edge'];pos=d['position'].astype(int);m=d['m'].astype(int)
 assert np.all((q['maxX']%2==1)&(q['maxY']%2==1))
 # A packet starts at a preassigned phase of the local scan; no signaling.
 opt=(edge==0)&(rem>=10)&(d['step']>=3)&(d['step']%2==0)
 both=opt&(m<2);b=np.flatnonzero(both)
 assert np.all(tu[b]==tu[b+1])and np.all(pos[b]==pos[b+1]+1)and np.all(edge[b+1]==0)
 digit=m.clip(0,2);nxt=np.r_[digit[1:],0]
 code=np.where(opt,np.where(digit==2,6,3*digit+nxt),0)
 assert np.array_equal((code[b]//3),digit[b])and np.array_equal((code[b]%3),digit[b+1])
 # Any last-group leakage at group boundaries?
 cond=(rem>=10)&(d['step']>=3)&(edge==0)&(m<2);ii=np.where(cond)[0]
 assert np.all(pos[ii+1]==pos[ii]-1)and np.all(edge[ii+1]==0)
 return d,q,rem,tu,opt,both,code
def summarize(i):
 d,q,rem,tu,opt,both,code=parse(i);pos=d['position'].astype(int);n=d['n'].astype(int);m=d['m'].astype(int);n1=(m>0).astype(int)+(d['edge']==0);tail=n-n1
 # multiple symbol alphabets: axis, digit packet, single digit, tail length
 nx=q['gx']+(q['maxX']>q['gx']);ny=q['gy']+(q['maxY']>q['gy'])
 agg2=np.minimum(nx,ny);paired=len(m)-both.sum();charged=paired+np.sum(tail>0)+np.maximum(nx,ny).sum()
 assert n.min()>=1 and n1.min()>=1 and tail.max()<=6
 b=int(source()[i]['bits']);scale=100/b
 outrow=dict(i=i,sites=len(m),bins=int(n.sum()+len(q['t'])),prefix=int(len(q['t'])),dual=int(agg2.sum()),head=int(n1.sum()),tu=len(q['gx']),tail=int(tail.sum()),depth6=int(sum(tail>0)),heads=int(paired),pairs=int(opt.sum()),two=int(both.sum()),symbols=int(charged),pct=100*(1-charged/(n.sum()+len(q['t']))),multi=int(sum((m>=2)&(d['edge']==0))),**{f'n{k}':int(np.sum(code[opt]==k))for k in range(7)})
 cl=[]
 for size in [2,3,4,8]:
  # at least one unexamined lower slot to avoid the forced final nonzero
  mask=(d['edge']==0)&(d['step']>size)&(d['step']%size==0)&(rem>=size*8)
  a=np.flatnonzero(mask)
  if len(a)==0:continue
  slots=a[:,None]+np.arange(size)
  assert np.all(pos[slots]==pos[a,None]-np.arange(size))and np.all(d['edge'][slots]==0)
  r=m[slots].clip(0,2);k=(r>0).sum(1);j=(r==2).sum(1)
  u=(r*3**np.arange(size)).sum(1);c=classes(size);vol=c[u,2];sc=c[u,0]
  assert np.all(sc==k*(k+1)//2+j)
  cost=sumc((d['sig'][slots]+d['g1'][slots]).sum(1))
  # class determined solely from packet entry information
  ctx=d['ctx'][a];cl0=(ctx-179)%30;cl0=np.where(ctx>=445,(ctx-445)%30,cl0);cl0=np.where(ctx>=837,(ctx-837)%30,cl0)
  cat=d['state'][a]*18+cl0
  features=[cat,cat*2+d['inter'][a],(cat*4+d['inter'][a]*2+(d['mode'][a]==2))*3+np.searchsorted([2,5],d['occupied'][a])]
  cl.append(dict(i=i,N=size,count=len(a),cost=cost,uniform=np.log2(vol).sum(),ceiling=(cost-np.log2(vol).sum())*scale))
  np.savez(cache/f'c_{i}_{size}.npz',value=u,count=sc,cls=np.stack(features))
 return outrow,cl
@lru_cache(None)
def classes(n):
 # sorted lexicographically by the integer value of the base-3 word inside each (K,H) class
 w=np.arange(3**n);r=w[:,None]//(3**np.arange(n))%3
 K=(r>0).sum(1);H=(r==2).sum(1)
 group=K*(K+1)//2+H
 rank=np.zeros_like(K);vol=np.zeros_like(K)
 for k in range(n+1):
  for h in range(k+1):
   hit=(K==k)&(H==h);a=math.comb(n,k)*math.comb(k,h)
   assert hit.sum()==a
   rank[hit]=np.arange(a);vol[hit]=a
 assert len(set(zip(group,rank)))==3**n
 return np.stack([group,rank,vol],1)
def table(rows):
 for size in [2,3,4,8]:
  hit=[t for t in rows if t['N']==size]
  def load(i):return dict(np.load(cache/f'c_{i}_{size}.npz'))
  v=[load(t['i']) for t in hit if t['i']in ids('learn')]
  k=(size+1)*(size+2)//2
  for tier,L in enumerate((72,144,864)):
   y=np.concatenate([a['cls'][tier].astype(int)*k+a['count']for a in v])
   freq=np.bincount(y,minlength=L*k).reshape(-1,k)+.5
   p=freq.sum(0);pp=(freq+32*p/p.sum());pp/=pp.sum(1,keepdims=True)
   for t in hit:
    a=load(t['i']);rank=-np.log2(pp[a['cls'][tier],a['count']]).sum()
    t['gain'+str(tier)]=(t['cost']-t['uniform']-rank)*100/int(source()[t['i']]['bits'])
def main():
 with ProcessPoolExecutor(4) as ex:z=list(ex.map(summarize,range(40)))
 write('packets',[t[0]for t in z]);y=sum([t[1]for t in z],[]);table(y);write('enum',y)
 for j in [2,3,4,8]:
  q=[x for x in y if x['N']==j and x['i']in ids('select')]
  print(j,np.round([np.mean([t[k]for t in q])for k in ['ceiling','gain0','gain1','gain2']],5))
if __name__=='__main__':main()
