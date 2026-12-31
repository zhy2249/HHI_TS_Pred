from codebook import *
def sample(i):
 anchor=baseline(i,0);x=group(i)
 j=x[:,:,:,:,0].reshape(len(x),-1,4).copy().transpose(0,2,1)
 return j,anchor['d'][:,0],anchor['best'][:,0],np.full(len(x),pct(i,1)),np.full(len(x),i)
def dataset(ii):
 s=[sample(i)for i in ii];return tuple(np.concatenate(q,0)for q in zip(*s))
def cap(z,take,k,share,dualit=45):
 j,d,b,w,ix=z;n=len(j);w=w/len(set(ix))
 paid=2-int(math.log2(k));base=w@(d-b)
 # One affine function per feasible basis + terminal, normalized per observation.
 gain=(d[:,None,None]+paid-j[:,:,take]).clip(min=0)
 if share:gain=gain.max(1,keepdims=True)
 y=np.ascontiguousarray(gain.transpose(1,2,0))
 h,L=y.shape[:2]
 def gather(q):
  return np.maximum.reduce([y[s,t] for s,row in enumerate(q)for t in row],initial=0.,axis=0) if any(q) else np.zeros(n)
 def select(best,ban,s):
  act=np.maximum(0,y[s]-best)@w
  if ban:act[ban]=-1.e30
  return int(np.argmax(act)),float(act.max())
 def improve(m):
  for _ in range(4):
   ch=0
   for s in range(h):
    for l in range(k):
     orig=m[s].pop(l);q=gather(m);t,price0=select(q,m[s],s)
     if price0<=np.maximum(0,y[s,orig]-q)@w+1.e-12:t=orig
     m[s].insert(l,t);ch+=int(t!=orig)
   if ch==0:break
  return m
 qs=[[]for _ in range(h)];best=np.zeros(n)
 for _ in range(k*h):
  choices=[]
  for s in range(h):
   if len(qs[s])==k:continue
   t,u=select(best,qs[s],s);choices.append((u,s,t))
  _,s,t=max(choices);qs[s].append(t);best=np.maximum(best,y[s,t])
 cand=[improve(qs),improve([list(range(k))for _ in range(h)])]
 fit=max(cand,key=lambda q:gather(q)@w)
 values=np.array([y[s,t]for s,row in enumerate(fit)for t in row])
 order=np.sort(np.r_[values,np.zeros((1,n))],axis=0)
 lower=order[-1]@w
 free=y.max((0,1))@w
 lo=order[-2].copy();hi=order[-1].copy()
 ub=free
 # Any nonnegative vector tau upper bounds the full problem.
 # Move extra column surpluses to high-coverage entries. Update only improves the best valid certificate.
 for it0 in range(dualit):
  tau=(lo+hi)*.5 if it0==0 else tau
  rc=np.maximum(y-tau,0)@w
  top=np.argsort(-rc,axis=1,kind='stable')[:,:k];slots=np.arange(h)[:,None]
  bound=tau@w+rc[slots,top].sum()
  assert bound+1.e-8>=lower
  ub=min(ub,bound)
  U=y[slots,top].reshape(-1,n);q=(U>tau).sum(0);a=(U>=tau).sum(0)
  step= .6/(it0+1)**.63
  tau=(tau+step*((q>1).astype(int)-(a==0).astype(int))).clip(0)
 ids0=take[np.array(fit)]
 if share:ids0=np.repeat(ids0,4,axis=0)
 assert abs(np.maximum.reduce([np.maximum(0,d+paid-j[:,s,t]) for s,row in enumerate(ids0)for t in row])@w-lower)<1e-8
 return dict(robust=lower-base,upper=ub-base,free=free-base,fee=paid,reach=len(np.unique(ids0)),menu='|'.join(','.join(map(str,row))for row in ids0))
def parse(t):
 return np.array([[int(k)for k in s.split(',')]for s in t['menu'].split('|')])
def choose(x,r,mode):
 ids0=parse(mode);n=len(x);bank0=x.reshape(n,-1,4,11)
 costs=np.stack([bank0[:,t,s]for s,row in enumerate(ids0)for t in row],1)
 return select(r['d'],alter(pick(costs),-int(mode['fee'])))
def prepare(z):
 global bundle
 bundle=z
def allcaps(job):
 scope,k,share,q=job
 take={'all':np.arange(28),'new':np.arange(4,24),'budget':np.arange(4),'noOriginal':np.arange(4,28)}[scope]
 c=cap(bundle,take,k,share,q)
 return dict(scope=scope,k=k,shared=int(share),**c)
def testcase(i,modes,save=None):
 a=baseline(i,0);x=group(i);r=[]
 for md in modes:
  c=choose(x,a,md)
  r.append(output(i,0,a,c,md['scope'],str(md['k'])+'_'+str(md['shared'])))
 return r
def calc(part,steps):
 z=dataset(groups()[part])
 jobs=[(p,k,s,steps)for p in ['new','all','budget']for k in [1,2,4]for s in [True,False]]
 with ProcessPoolExecutor(5,initializer=prepare,initargs=(z,))as ex:m=list(ex.map(allcaps,jobs))
 return [dict(split=part,**d)for d in m]
if __name__=='__main__':
 m=calc('learn',22);write('book',m)
 with ProcessPoolExecutor(5)as ex:u=sum(ex.map(testcase,ids('learn')+ids('select'),[m]*17),[])
 write('book_points',u);r=agg(u,'book_mean')
 for t in r:
  if t['split']!='select':continue
  z=next(x for x in m if x['scope']==t['name']and t['rule']==f"{x['k']}_{x['shared']}")
  print(t['name'],t['rule'],np.round([z['robust'],z['upper'],*[t[k]for k in ['raw','local','post','alt']]],5),z['menu'],flush=True)
