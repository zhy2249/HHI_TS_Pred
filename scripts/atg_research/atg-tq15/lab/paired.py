"""Matched legacy words, exact repeated labels. Estimate bit-equivalent incremental value."""
from grade import *
def make(i,kind):
 if kind=='W':
  b,z=exact(i);m=z[:,0]
  r=b.R[z];d=b.D[z]
  assert np.array_equal(r,np.repeat(r[:,0:1],r.shape[1],1))
  fr=b.fr[m];l=b.L[m];K=b.K[m];U=b.u[m];V=b.v[m];S=b.s[m];eq=b.wh[m]
  typ=b.T[m];I=b.I[m];dc=b.dc[m];qp=b.qp[m]
  ids0=np.arange(len(z));prior=b.base
 else:
  a,t,j,r,d=archived(i);r=r[j];d=d[j];x=a[j]
  _,w,h,qp,I,S,l,K,U,V,typ,ib,nst,dc,org,br,ob=x.T
  eq=w*h;fr=0*l;ids0=np.arange(len(j));prior=r[:,0]+d[:,0]
 assert np.all(K>0)and np.all((U%2)==(S%2^(S>>1)))
 return dict(fr=fr,L=l,K=K,U=U,V=V,S=S,N=eq,T=typ,I=I,dc=abs(dc),qp=qp,G=d[:,:1]-d,M=r-r[:,:1],d=d,R=r)
def group(c,obs):
 K=c['K'];l=c['L'];s=c['S'];ty=c['T'];U=c['U'];V=c['V'];dc=c['dc'];N=c['N']
 if obs==0:return 0*l
 if obs==1:return np.searchsorted([1,2,4,8,16,32],K)
 if obs==2:return 4*(K>1)+s
 if obs==3:return 3*np.searchsorted([1,4,16],K)+np.searchsorted([0,3],ty)
 if obs==4:return 8*np.searchsorted([1,3,7],K)+np.searchsorted([1,2,3,4,6,8,12],U-K)
 if obs==5:return 3*(np.searchsorted([1,2,4,8,16],K)*3+np.searchsorted([1,3],U-K))+np.searchsorted([0,3],ty)
 if obs==6:return 16*np.searchsorted([0,1,3,7],l)+4*s+np.searchsorted([1,2,4],U)
 if obs==7:return 8*np.searchsorted([1,2,4,8,16],K)+np.minimum(7,V//K)
 if obs==8:return group(c,5)*4+s
def table(y):
 # each column is a complete reconstruction. fixed actions precede all binary menus
 count=y.shape[1];h,k=np.triu_indices(count,1)
 return np.c_[y,np.maximum(y[:,h],y[:,k])-1],np.c_[np.r_[np.arange(count),h],np.r_[np.arange(count),k]]
def aggregate(c,obs):
 g=group(c,obs);b,m=table(c['G'])
 z=np.zeros((256,b.shape[1]));np.add.at(z,g,b);assert g.max()<len(z)
 return z,np.bincount(g,minlength=256),m
def audit(bank,kind):
 rows=[];combos=[];rel=[]
 n=bank[0]['G'].shape[1]
 for i,c in enumerate(bank):
  g=c['G'];M=c['M'];F=c['fr'];units=len(g)
  for ia,ib in it.combinations(range(n),2):
   a=g[:,ia];b=g[:,ib];f=a-b;pay=np.maximum(a,b)
   pairFee=(np.sum(pay)-max(np.sum(a),np.sum(b)))
   assert abs(pairFee-.5*(np.abs(f).sum()-abs(f.sum())))<1e-6
   h=pct(i,1)
   combos.append(dict(i=i,kind=kind,a=ia,b=ib,n=units,share=(M[:,ia]==M[:,ib]).mean(),one=np.sum(a)*h,two=np.sum(b)*h,price=h*units,complement=h*pairFee,inc=h*(pairFee-units),before=h*pay.sum(),net=h*(pay.sum()-units),signal=h*np.maximum(pay-1,0).sum(),equiv=h*np.maximum(0,pay).sum(),winA=int(sum(f>0)),winB=int(sum(f<0))))
  free=g.max(1);h=pct(i,1);rel.append(dict(i=i,kind=kind,n=units,fraction=h*units,free=h*free.sum(),net1=h*(free-1).sum(),favorable=h*(free-1).clip(0).sum(),onebit=h*(free>1).sum(),first=h*free[F==0].sum(),later=h*free[F>0].sum(),idealK=h*(free-(n-1).bit_length()).sum()))
 for obs in range(9):
  mats=[];units=[]
  for i,z in enumerate(bank):
   b,s,mid=aggregate(z,obs);mats.append(b*pct(i,1));units.append(s)
  vals=np.array(mats);cnt=np.array(units)
  for who in [(0,1,2,3),(0,1),(2,3),(0,2),(1,3),(0,),(1,),(2,),(3,)]:
   test=sum(vals[list(who)]);pt=test.argmax(1);base=test[:,:n].argmax(1)
   for i in range(4):
    aa=vals[i];j=np.arange(len(pt));paid=aa[j,pt];fixed=aa[j,base];a0=cnt[i]*(pt>=n)
    rows.append(dict(i=i,kind=kind,obs=obs,train=''.join(map(str,who)),inside=int(i in who),cells=int(np.sum(cnt[i]>0)),single=fixed.sum(),net=paid.sum(),inc=paid.sum()-fixed.sum(),charge=pct(i,a0.sum()),used=a0.sum()))
 return rows,combos,rel
if __name__=='__main__':
 A=[]
 for kind in ['W','J']:
  R,C,D=audit([make(i,kind)for i in range(4)],kind)
  A.append((R,C,D))
  print(kind,'price1',np.mean([[t[k]for k in ['fraction','free','net1','favorable','first','later']]for t in D],0).round(5))
  for j in range(9):
   z=[q for q in R if q['obs']==j]
   x=np.array([[np.mean([q[k]for q in z if q['train']in f and q['inside']==m])for k in ['single','net','inc','charge']]for f,m in [(['0123'],1),(['01','23'],0),(['02','13'],0)]])
   print(j,x[0].round(5),x[1:,2].round(5))
 for k,x in zip(('policies','dual','ideal'),zip(*A)):write(k,sum(x,[]))
