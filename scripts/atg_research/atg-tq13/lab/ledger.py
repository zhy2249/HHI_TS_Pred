from menu import *
from itertools import product
M={'base':('S','0000'),'E32':('S','1111'),'E34':('S','3333'),'S32':('S','1313'),'S4':('S','1310'),'T32':('T','13001313'),'C32':('C','13001313'),'K32':('K','13001313'),'EP':('S','0000'),'FREE':('S','0000'),'Tonly':('T','11001111')}
def ledger(i):
 b=bank(i);sel=b.j0;t=b.id
 x,o,l,w,d,p,In,ty,n=inp(i);u,e,j=coords(l)
 base=((np.bincount(u,abs(o)*(j%2==0)).astype(int)%2)+2*(np.bincount(u,abs(o)*(j%2==1)).astype(int)%2))
 assert np.array_equal(b.s[sel],base)
 assert (b.u[sel]==np.add.reduceat(abs(o),e-l)).all() and (b.v[sel]==np.add.reduceat(o.astype('i8')**2,e-l)).all()
 assert ((b.v[sel]-b.u[sel])//2%2==np.add.reduceat(abs(o)//2,e-l)%2).all()
 j0=b.j0;fixed=b.F<0
 for m in range(9):
  orig=np.where((b.F==m)&np.r_[np.diff(b.F)!=0,True])[0]
  assert np.array_equal(t[orig],np.arange(len(j0)))
  for a in [b.s,b.u,b.v,b.K,b.L,b.dc]:assert (a[orig]==a[j0]).all()
  fixed[orig]=True
 B,jb=b.choose(np.where(b.F<=0,0.,1.e15));assert np.allclose(B,b.base)
 d=[];q=[];example=[]
 for name,(tag,word) in M.items():
  code=tags(b,tag);map0=np.array(list(map(int,word)))[code];on=(b.L>=32)&(map0!=0)
  ok=(b.F<=0)|(on&(b.F==map0));fee=on.astype(int)
  if name in ['EP','FREE']:
   on=(b.L>=32);ok=(b.F<=0)|(on&np.isin(b.F,[1,3]));fee=np.where(on,1+(b.F>0).astype(int),0)if name=='EP'else np.zeros_like(t)
  charges=fee+np.where(ok,0,1.e15)
  C,ind=b.choose(charges)
  z=B-C;f0=np.minimum.reduceat(b.J+np.where(fixed,charges,1.e15),j0)
  assert np.all(f0>=C-1e-6)
  assert np.all(ok[ind])
  gain=b.pc(z);penalty=b.pc(fee[ind]);dist=b.pc(b.D[jb]-b.D[ind]);rate=b.pc(b.R[jb]-b.R[ind]);f=b.pc(b.J[j0]-f0)
  assert abs(dist+rate-penalty-gain)<1.e-7
  scaled=(b.F[ind]>0)
  d.append(dict(i=i,case=row(i)['case'],method=name,tu=len(B),original=int(on[j0].sum()),flags=int(fee[ind].sum()),active=int(sum(scaled)),seven=int(sum(b.F[ind]==1)),six=int(sum(b.F[ind]==3)),net=gain,debit=penalty,D=dist,R=rate,search=b.pc(b.J[j0]-B),sameword=f,net24=gain-2400/bits(i),plus=b.pc(z.clip(min=0)),minus=b.pc(z.clip(max=0)),early=b.pc(z[p==0]),later=b.pc(z[p>0]),moveL=b.pc(z[b.L[ind]!=b.L[jb]]),cross=int(sum(on[ind]!=on[jb])),priceUp=np.sum(ok&~fixed&(b.F>=1)),intra=b.pc(z[In==1]),inter=b.pc(z[In==0]),dct=b.pc(z[ty==0]),nst=b.pc(z[(ty>0)&(ty<4)]),mts=b.pc(z[ty>=4]),forcedloss=b.pc(B-b.min(b.J+fee+np.where(b.F<=0,0,1.e15)))))
  if name!='T32':continue
  # Controlled pool truncations, always use each candidate's own tag and own last index.
  for x0,extra in [('all',np.ones(len(t),bool)),('anchorL',b.L==b.L[j0][t]),('sameL',b.L==b.L[jb][t]),('sameK',b.K==b.K[jb][t]),('sameKL',(b.K==b.K[jb][t])&(b.L==b.L[jb][t])),('originalSized',b.wh>=64),('onlyDCThost',b.T==0),('branchOnly',b.L[j0][t]>=32),('sevenOnly',b.F==1),('sixOnly',b.F==3)]:
   for how in ['new','both'] if x0 in ['anchorL','sameL','sameK','sameKL'] else ['new']:
    good=extra if how=='both' else extra|(b.F<=0)
    d0,b0=b.choose(np.where(good&(b.F<=0),0.,1.e15));d1,v=b.choose(np.where(good,charges,1.e15))
    assert np.all(d1<1.e10)
    q.append(dict(i=i,kind=x0,which=how,net=b.pc(d0-d1),flags=int(sum(fee[v])),extra=int(np.sum(ok&good&(b.F>=1))),active=int(sum(b.F[v]>0))))
  demo={}
  for u0 in np.flatnonzero(scaled):
   v=ind[u0];x1=jb[u0];a=b.F[v]
   if a not in demo or z[u0]<demo[a]['gain'] and z[u0]>.25:
    demo[a]=dict(i=i,tu=int(u0),mode=a,s=b.s[v],U=b.u[v],V=b.v[v],K=b.K[v],L=b.L[v],s0=b.s[x1],K0=b.K[x1],L0=b.L[x1],label=code[v],dD=b.D[v]-b.D[x1],dR=b.R[v]-b.R[x1],bit=fee[v],gain=z[u0])
  example+=list(demo.values())
 return d,q,example
if __name__=='__main__':
 q=[ledger(i)for i in range(4)]
 for name,t in zip(['raw','shortcuts','example'],zip(*q)):write(name,sum(t,[]))
 for k in M:
  a=[r for x in q for r in x[0] if r['method']==k]
  print(k,np.mean([[t[v]for v in ['net','debit','D','R','sameword','net24','early','later','moveL','forcedloss']]for t in a],0).round(5))
 for x in zip(*[h[1]for h in q]):print(x[0]['kind'],x[0]['which'],round(np.mean([v['net']for v in x]),5))
