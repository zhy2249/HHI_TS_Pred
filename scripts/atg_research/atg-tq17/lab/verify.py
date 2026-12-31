from adaptive import *
from repair import lib4
from partial import M as bounds
def checkDP():
 rng=np.random.default_rng(170624)
 total=0;tests=0;cmp=0
 for t in range(32):
  n=6;idx=I([rng.integers(0,8)]);ix=I([1,2,2,3,4,5]);end=F(rng.random(n)*4);st=I(np.arange(n));x=I(rng.integers(-48,49,n));d=F([rng.choice([6,7.5,12.5])]);w=F([rng.uniform(.001,.07)])
  def lattice(z):
   q=int(abs(z)/(2*d[0]));return [0]+list(range(max(1,q-1),max(2,q+2)+1))
  u=np.array(list(it.product(*map(lattice,x))),'i4')
  u=u[np.any(u[:,1:],1)];total+=len(u)
  s=np.zeros(len(u),'i4');h=s.copy();last=n-1-np.argmax(u[:,::-1]!=0,axis=1)
  loss=end[last].copy()
  for j in range(n-1,-1,-1):
   a=u[:,j];q=np.where(a>0,2*a-s%2,0)
   j0=np.floor(q*d[0]+.5);j1=np.floor((q+1)*d[0]+.5);z=np.where(q>0,np.floor(j0+(j1-j0)*(63//q.clip(min=1))/1024),0)
   loss+=w[0]*(abs(x[j])-z)**2+np.where(j<=last,rate[idx[0],ix[j],np.where(j==last,4,s),a],0.)
   s=(587280912>>(8*s+4*(a%2)))&15
   h^=(a%2)*(1+j%3)
  val=np.full(16,1e20)
  np.minimum.at(val,h*4+s,loss)
  known=np.isfinite(val)&(val<1e19)
  best=I(np.zeros(4))
  for k,fn in enumerate([lib2.bridge,lib4.repair,L.adaptive]):
   m=I(np.zeros((16,n)));y=I(m.copy());j=F(np.empty((16,4)));p=rate if k<2 else rate9
   fn(1,n,*addr(x,d,w,idx,ix,p,end,st),1,1.,1,*addr(m,y,j),*([4]if k==0 else addr(best)if k==1 else []))
   if k==0:
    assert np.allclose(val[known],j[known,0],atol=1.e-9,rtol=1.e-10)
    assert np.all(j[~known,0]>1e15);tests+=known.sum()
   if k==1:
    assert (j[:,0]>=val-1e-7).all()
    assert np.allclose(j[:,0].reshape(4,4).min(0),val.reshape(4,4).min(0))
    assert np.allclose(j[np.arange(4)+4*best,0],val.reshape(4,4).min(0))
   ok=j[:,0]<1e20
   prices=F(np.empty((16,4)));uu=I(np.repeat(idx,16))
   lib.charge(16,n,*addr(m,uu,ix,st,rate,rate9,end,prices))
   assert np.allclose(prices[ok,int(k==2)],j[ok,1]);assert (prices[ok,2]==np.arange(16)[ok]%4).all()
   assert np.allclose(j[ok,0],np.sum((x-y[ok])**2,1)*w+j[ok,1])
   assert np.array_equal(np.bitwise_xor.reduce((m[ok]&1)*(1+st%3),axis=1),np.arange(16)[ok]//4)
   cmp+=ok.sum()
 return tests,total,cmp
def finite():
 rng=np.random.default_rng(173)
 scores=rng.integers(0,17,(13,4,24))
 x=enumerate_best(scores)
 t=np.indices((24,)*4).reshape(4,-1)
 y=np.zeros(t.shape[1])
 for u in scores:y+=u[np.arange(4)[:,None],t].max(0)
 assert np.array_equal(x.ravel(),y)
 count=0
 for l in range(6):
  for n in range(1,11):
   j=np.arange(l,l+n);col=1+j%2+4*(1+j%3)
   for s in it.product([0,1],repeat=n):
    k=np.bitwise_xor.reduce(col*np.array(s))
    assert bounds[l,min(n,6),k]<=sum(s);count+=1
 return len(y),count
def checks():
 p,q,c=checkDP();a,b=finite()
 for v in read(data/'ingest.csv'):assert sha(data/('b'+v['i']+'.npz'))==v['data']
 for v in read(data/'pairs.csv'):assert sha(data/('t'+v['i']+'.npz'))==v['archive']
 for v in read(out/'bounds.csv'):
  if v['scope']!='window':continue
  f=v['tag'];d=read(out/('ablation.csv' if f in ['DB','DC','cross']else 'points.csv'))
  k='interaction'if f=='cross'else f
  y=next(t for t in d if t['i']==v['i'] and t['tag']==k)
  for suf,key in [('', 'raw'),('Post','post'),('Local','local'),('Alt','alt')]:
   m=float(v['mid'+suf])
   assert np.isclose(m,float(y[key]),atol=3e-7)and float(v['low'+suf])<=m+1e-9<=float(v['high'+suf])+1e-8
 for g in read(out/'decompose.csv'):
  assert np.isclose(float(g['raw']),float(g['recovered'])+float(g['natural'])-float(g['lost']))
 for g in read(out/'points.csv'):assert np.isclose(float(g['raw']),float(g['R'])+float(g['D']))
 z=[dict(check=s,count=n)for s,n in [('independent DP minima',p),('small words',q),('path checks',c),('maps',a),('partial masks',b)]]
 write('checks',z);print(z)
if __name__=='__main__':checks()
