"""Archive price gates. A Q observation is one original TU with one matched entry."""
from ledger import *
from wdata import WBank
thresholds=[0,.125,.25,.5,1,2,4,1e12]
def Q(i):
 b=Panel(i);o=b.owner
 d=(b.D[b.off][o]-b.D)/b.lam[o]; r=(b.R[b.off][o]-b.R)/32768
 assert np.allclose(d+r,b.J)
 z=[]
 for area,mask in [('same',b.same),('cg',b.same&b.local),('sameL',b.same&b.local&b.fixed),('k',b.same&b.local&(b.dk!=0)),('move',b.same&b.local&b.exchange)]:
  for cap in thresholds:
   cond=mask&(b.f<=3)&(abs(r)<=cap)
   j=b.choose(cond);val=b.J[j];win=val>1e-10;count=np.add.reduceat(cond.astype(int),b.off)
   net1=np.maximum(0,val-1)
   l=b.choose(cond&(abs(d)<=.5),b.J)
   z.append(dict(i=i,scope=area,cap=cap,n=b.w.sum(),records=cond.sum(),blocks=b.w@(count>0),hits=b.w@win,net=b.pc(val),D=b.pc(d[j]),R=b.pc(r[j]),first=b.pc(val*(b.fr==0)),K=b.pc(val*(b.dk[j]!=0)),gain1=b.pc(net1),bothClose=b.pc(b.J[l])))
 return z
def W(i):
 b=WBank(i);id=b.id
 out0=[]
 for name,orig in [('current',b.j0),('prior',b.choose(np.where(b.F<=0,0.,1.e20))[1])]:
  eq=b.s==b.s[orig][id]
  v=b.J[orig][id]-b.J;u=b.R[orig][id]-b.R
  for kind,mask in [('any',b.F>=1),('scale',np.isin(b.F,[1,2,3,4])),('rotation',b.F>=5)]:
   for cap in thresholds:
    c=eq&(abs(u)<=cap)
    un=b.max(np.where(eq&(b.F<=0),v,0.))
    young=b.max(np.where(c&mask,v,-1.e12))
    diff=np.maximum(young-un,0.)
    y=b.max(np.where(c&mask& (b.L==b.L[orig][id]),v,-1e12))
    pre=b.max(np.where(c&mask,v,0.))
    out0.append(dict(i=i,anchor=name,scope=kind,cap=cap,tu=b.n,seen=int(sum(young>-1.e10)),wins=int(sum(diff>1e-8)),old=b.pc(un),before=b.pc(pre),net=b.pc(diff),first=b.pc(diff*(b.fr[orig]==0)),paid1=b.pc((diff-1).clip(0)),Lheld=b.pc(np.maximum(y-un,0.))))
 return out0
def archived(i):
 z=np.load(data/f'orbit{i}.npz');r=z['rate'].T/32768;D=z['dist'].T/z['lam'][:,None];m=z['meta'].T
 t=m[:,0]-1;start=np.flatnonzero(np.r_[True,np.diff(t)!=0]);assert np.all(t[start]==np.arange(len(start)))
 return m,t,start,r,D
def J(i):
 m,t,start,r,D=archived(i)
 n=len(start);s=m[:,5];old0=(D+r)[:,0];oo=lambda x:np.minimum.reduceat(x,start,axis=0)
 use=s==s[start][t]
 old=oo(np.where(use,old0,1e10))
 assert np.all(old<=old0[start]+1e-8)
 rows=[]
 for name,allow in [('origin',np.arange(len(t))==start[t]),('same',use),('all',np.ones(len(t),bool))]:
  ref=oo(np.where(allow,old0,1e10))
  for mode in ['historic','common']:
   R=r if mode=='historic'else np.broadcast_to(r[:,:1],r.shape)
   for cap in (thresholds if mode=='historic'else [0]):
    ok=allow[:,None]&(abs(R-R[:,:1])<=cap)
    value=oo(np.where(ok,D+R,1e10))
    best=np.min(value,1);diff=ref-best;g0=old0-(D+R).min(1)
    seen=oo(np.where(allow,-ok[:,1:].sum(1),0))<0
    pc=lambda x:pct(i,np.sum(x))
    # restrict to a single shared action plus the old center
    two=np.maximum(ref[:,None]-value,0)
    rows.append(dict(i=i,anchor=name,mode=mode,cap=cap,tu=n,available=seen.sum(),gain=pc(diff),const=max(pc(two[:,j])for j in range(1,7)),wins=int(sum(diff>1e-9)),one=pc((diff-1).clip(0)),mark=pc(diff-1)))
 return rows
if __name__=='__main__':
 ii=range(6)if 'all'in sys.argv else range(4)
 with ProcessPoolExecutor(3)as ex:q=list(ex.map(Q,ii))
 write('q',sum(q,[]));w=list(map(W,range(4)));write('w',sum(w,[]));j=list(map(J,range(4)));write('j',sum(j,[]))
 for k,vs in zip(['Q','W','J'],[q,w,j]):
  for x in zip(*vs):
   a=x[0]
   if 'scope'in a and a['scope']not in ['same','cg','any']: continue
   if 'anchor'in a and a['anchor']not in ['same','current','prior']:continue
   z= ['records','blocks','hits','net','D','R']if k=='Q'else (['seen','wins','net','paid1','Lheld']if k=='W'else ['available','gain','const','one','mark'])
   print(k,a.get('anchor',''),a.get('scope',a.get('mode','')),a['cap'],np.mean([[v[h]for h in z] for v in x],0).round(5))
