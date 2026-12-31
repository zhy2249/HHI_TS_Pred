from finalize import *
def exhaust():
 rng=np.random.default_rng(160622);n=4
 count=0;paths=0
 for trial in range(64):
  q=np.array([rng.integers(0,4)],'i4')
  z=rng.integers(-42,43,n,dtype='i4')
  d=np.array([rng.choice([4.5,8,10.,17.5])]);lam=np.array([rng.uniform(.001,.03)])
  first=trial%2;ix=I([1,2,3,4]);lt=F(rng.random(n)*5);idx=I(np.arange(4));span=1
  optim=np.full((5,4),np.inf)
  def options(v):
   b=int(abs(v)/(2*d[0]));return [0]+list(range(max(1,b-span),max(2,b+span+1)+1))
  for word in it.product(*(options(v)for v in z)):
   if not sum(word):continue
   l=max(j for j,m in enumerate(word)if m)
   if l<first:continue
   s=0;v=lt[l];u=[0]*4
   for j in reversed(range(n)):
    m=word[j];a=(2*m-s%2)if m else 0
    b=int(d[0]*a+.5);c0=int(d[0]*(a+1)+.5)
    r=((1024-63//a)*b+(63//a)*c0)//1024 if a else 0
    v+=(abs(z[j])-r)**2*lam[0]
    if j<=l:v+=rate[q[0],ix[j],4 if j==l else s,m]
    s=(587280912>>(s*8+4*(m%2)))&15
    u[0]^=[1,2,0,0][j]*(m%2)
    u[1]^=(j%3+1)*int(m>0);u[2]^=([1,2,0,0][j]*(m%2))^((m//2%2)*(j%3+1));u[3]^=(j%3+1)*(m%2)
   for k,m in enumerate([s]+u):optim[k,m]=min(optim[k,m],v)
   paths+=1
  for k in range(5):
   m=I(np.zeros((4,n)));b=I(np.zeros((4,n)));score=F(np.zeros((4,4)))
   f=lib.coset if k else lib.minimize
   f(1,n,*addr(z,d,lam,q,ix,rate,lt,idx),first,1.,span,*addr(m,b,score),*([k]if k else []))
   assert np.allclose(optim[k],score[:,0],atol=1.e-9,rtol=1.e-11),(trial,k)
   assert np.allclose(score[:,0]-score[:,1],((z-b)**2).sum(1)*lam[0],atol=1.e-9)
   count+=4
 return count,paths
def bounds():
 rng=np.random.default_rng(952);a=0
 for _ in range(28):
  m=rng.uniform(0,3,(9,2,5))
  for k in [1,2,3]:
   tau=rng.uniform(0,3,9)
   u=tau.sum()+np.sort(np.maximum(m-tau[:,None,None],0).sum(0),axis=1)[:,-k:].sum()
   opts=list(it.combinations(range(5),k))
   for x,y in it.product(opts,repeat=2):
    actual=np.maximum(m[:,0,x].max(1),m[:,1,y].max(1)).sum();a+=1;assert actual<=u+1e-8
 return a
def report():
 y=read(out/'comparison.csv');b=read(out/'work.csv');z=[]
 for name,s in groups().items():
  points=[t for t in y if int(t['i'])in s and t['variant']=='RP']
  for q in points:
   r=lambda k:float(q[k])
   assert r('lo')<=r('scenario')+1.e-9<=r('hi')+2e-9
   assert np.isclose(r('D')+r('R'),r('scenario')) and np.isclose(r('scenario'),r('added')-r('lost'))
   assert np.isclose(r('scenario'),r('inter')+r('intra'))
  measures=['lo','scenario','hi','local','post','alt']
  agg=lambda ar:sum(ar)/len(ar)
  w=np.array([int(rows[int(t['i'])]['whole_bits']) for t in points])
  a=np.array([[float(t[m])for m in measures]for t in points]);x=[u for u in b if int(u['i'])in s]
  raw=a[:,1];post=a[:,4]
  z.append(dict(split=name,n=len(points),**{k+'_positive':v for k,v in zip(measures,(a>0).sum(0))},rawMedian=np.median(raw),rawPooled=np.average(raw,weights=w),postPooled=np.average(post,weights=w),header=agg(2400/w),**{k:sum(int(t[k])for t in x)for k in ['N','added','displaced','used','switch']},meanBudget=agg([float(t['extraFraction'])for t in x]),narrow=agg([float(t['ceiling2'])for t in x]),erasure=agg([float(t['penaltyBits'])for t in x])))
 write('robust',z)
 for t in z:
  if t['split']in ['L26','eval']:print(t)
def memory():
 # effective indices for the three new matrices in the partial bank, by dimension
 entries=[]
 for desc,b,t,name in [('P1',0,3,'graph0_3'),('R20',1,0,'cold10_5'),('R25',1,5,'cold10_5')]:
  B=get(name);v,w=indices(t,b)
  for n,z in B.items():
   for k in sorted(set([v,w])):
    u=z[k];c=u/(64*math.sqrt(n));L=np.linalg.svd(c,compute_uv=False)
    entries.append(dict(variant=desc,k=k,n=n,coeff=n*n,mx=abs(u).max(),minsv=L.min(),maxsv=L.max(),sumabs=abs(u).sum(0).max(),sha=hashlib.sha256(u.astype('<i2').tobytes()).hexdigest()))
 write('operators',entries)
 print('matrix',sum(t['coeff']for t in entries),max(t['mx']for t in entries),min(t['minsv']for t in entries),max(t['maxsv']for t in entries))
if __name__=='__main__':
 total,words=exhaust();captests=bounds();report();memory()
 iid=read(out/'identity.csv');a=sum(int(t['tu'])for t in iid);b=sum(int(t['mts'])for t in iid)
 assert (a,b)==(231548,113063)and not sum(int(t['ambig'])for t in iid)
 for r in read(data/'ingest.csv'):assert sha(data/f"b{r['i']}.npz")==r['data']
 for r in read(data/'pairs.csv'):assert sha(data/f"t{r['i']}.npz")==r['archive']
 for k in ['book','limit_eval','limit_select']:
  for r in read(out/(k+'.csv')):
   assert float(r['robust'])<float(r['upper'])+1e-8<=float(r['free'])+1e-7
 write('checks',[dict(test=name,n=n)for name,n in [('independent DP costs',total),('enumerated words',words),('dictionary bounds',captests),('original integer residuals',a),('explicit MTS',b)]])
 print(total,words,captests)
