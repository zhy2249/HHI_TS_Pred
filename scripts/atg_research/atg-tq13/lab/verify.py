"""Independent checks of finite weighted paths, selector upper relaxation, terminal state, quantization prices."""
from grade import *
from selector import Search
from wide import WBank
def verifyDP():
 rng=np.random.default_rng(130103)
 results=[]
 for fixed in (0,1,2):
  b=Batch(0);N=50; b.l=H(rng.integers(0,4,N));u,e,j=coords(b.l);q=len(u)
  b.w=F(2**rng.uniform(-7,-3,N));b.d=F(rng.choice([5.,7.125,20.,24.,51.],N))
  b.x=F(b.d[u]*rng.uniform(-0.5,3,q));b.o=H(rng.integers(0,4,q));b.o[e]=rng.integers(1,4,N)
  b.k=H(rng.integers(0,80,q));b.args=ptr(b.l,b.x,b.o,b.w,b.d,b.k,b.r)
  v=make(b,span=3,start=0,fixed=fixed);worst=0;paths=0;visits=0
  for i,l in enumerate(b.l):
   pick=np.arange(e[i],e[i]-l-1,-1);options=[]
   for idx,k in enumerate(pick):
    target=b.x[k]if fixed else abs(b.x[k])
    ms=range(0 if idx else 1,max(int(target/(b.d[i]*1.5))+4,5)+1)
    if fixed==1:ms=[m for m in ms if (m>0)==(b.o[k]!=0)]
    if fixed==2:ms=[int(b.o[k])]
    options.append(ms)
   x=np.full((3,8),1e50);values=np.array(list(it.product(*options)),int)
   paths+=len(values);s=np.zeros(len(values),int);r=np.zeros(len(s));d=np.zeros((3,len(s)))
   for j0,k in enumerate(pick):
    m=values[:,j0];target=b.x[k]if fixed else abs(b.x[k])
    r+=b.r[(s%4)*80+b.k[k],m]
    t=np.where(m,2*m-s%2,0);a=center(t,b.d[i])
    for layer,mul in enumerate([8,7,6]):d[layer]+=(target-np.floor((a*mul+4)/8))**2*b.w[i]
    p=m%2;s=np.array([0,2,1,3])[s%4]^p^(4*((s//4)^((m//2)%2)))
   for layer in range(3):np.minimum.at(x[layer],s,r+d[layer])
   seen=v[i,:120:5].reshape(3,8);assert np.array_equal(seen<1e30,x<1e30)
   err=np.abs(seen-x)[x<1e30].max();visits+=sum((x<1e30).flatten());worst=max(worst,float(err));assert err<1e-7
  results.append(dict(test='dp',code=fixed,blocks=N,items=paths,error=worst,compared=visits))
 for k in [2,3,4]:
  worst=0;covered=0
  for j in range(100):
   a=rng.integers(-5,4,(25,k,4)).astype(float);a[rng.random(a.shape)<.3]=-1e6;a[:,0,0]=0
   f=Search(a);u0=f.solve();p=np.array(list(it.product(range(4),repeat=k)))
   expected=a[:,np.arange(k),p].max(2).sum(0).max()
   assert abs(f.best-expected)<1e-8 and f.best<=f.initial+1e-8
   worst=max(worst,abs(f.best-expected));covered+=len(p)
  results.append(dict(test='search',code=k,blocks=100,items=covered,error=worst,compared=100))
 write('checks',results)
def verifyW():
 gg=[];a=read(out/'raw.csv')
 for i in range(4):
  b=WBank(i);best=np.full(b.n,np.inf);new=best.copy();counts=0
  for t in range(len(b.id)):
   m=b.F[t];l=b.L[t];u=b.u[t];v=b.v[t];s=b.s[t];j=b.id[t]
   price=b.R[t]+b.D[t]
   if m<=0:best[j]=min(best[j],price)
   if m not in [-1,0,1,3]:continue
   if l<32 or (s>=2 and (v-u)%4==0):
    if m<=0:new[j]=min(new[j],price)
   elif m<=0 or m==(3 if s%2 else 1):
    counts+=1;new[j]=min(new[j],price+1)
  expected=next(float(h['net'])for h in a if h['method']=='T32'and int(h['i'])==i)
  val=pct(i,(best-new).sum())
  assert abs(val-expected)<1e-8
  gg.append(dict(i=i,case=row(i)['case'],rows=len(b.id),checked=counts,expected=expected,independent=val))
 write('check_w',gg)
def inspectL(i):
 x,o,l,w,d,p,I,t,n=inp(i);u,e,j=coords(l);origin=row(i)
 meta=read(data/'sources.csv')[i]
 assert origin['case']==meta['case']
 if i<6:
  old1=read(data/'inputs_q.csv')[i];assert old1['stream']==meta['stream_sha']and int(old1['totalBits'])==bits(i)
 else:
  old1=point(i)
  for name in ['data_sha','stream_sha','raw_sha','recon_sha','tree','seq_sha','cfg_sha']:assert old1[name]==meta[name]
  assert int(old1['whole_bits'])==bits(i)
 # full span magnitude and receipt checks
 if i<6:
  q=inp(i);s0=int(np.sum(l>=32));heavy=(l>=32);slot=int(sum(l+1));mark=int(sum(l[heavy]+1));nf=len(o);nz=int(sum(o!=0));mov=int(np.sum(o[heavy[u]]!=0))
 else:
  tu,ac=old(i);l=tu[:,3];heavy=(l>=32);slot=int(sum(l+1));mark=int(sum(l[heavy]+1));nf=slot;nz=len(ac);s0=int(sum(heavy));mov=int(tu[heavy,11].sum())
  assert len(n)==int((tu[:,[6,7,8]]==0).all(1).sum())
 return dict(i=i,case=origin['case'],cfg=origin['cfg'],bits=bits(i),tu=len(l),path=len(n),span=nf,active=s0,positions=mark,slots=nz,nonzero=mov,prop=mark/slot,increase=5*mark/slot,carrierCap=pct(i,s0))
if __name__=='__main__':
 verifyDP();verifyW();write('reach',[inspectL(i) for i in range(32)])
