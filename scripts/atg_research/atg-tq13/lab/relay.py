from wide import *
from selector import Search
from functools import lru_cache
@lru_cache(None)
def bank(i):return WBank(i)
def tags(b,key):
 c=b.v//2%2;s=b.s;h=(b.v-b.u)//2%2
 return {'E':s*0,'S':s,'O':b.v%4,'C':s+4*c,'T':s+4*h,'A':s+4*(b.u//2%2),'K':s+4*(b.K%2),'M':s+4*(b.u>b.K),'P':s+4*(b.u>2*b.K),'H':s+4*(b.u*b.u>=4*b.v)}[key]
def gate(b,y):
 if y==0:return b.L>=32
 if y==1:return b.L>=64
 if y==2:return b.K>=16
 if y==3:return b.u>=24
 if y==4:return (b.L>=32)|(b.K>=16)
 if y==5:return (b.L>=16)&(b.K>=8)
def cell(b,tag,k):
 t=tags(b,tag);m=max(t)+1
 n=b.n;cond=gate(b,k)
 fixed=b.max(np.where(b.F<=0,b.g-cond,-1e10))
 g=np.broadcast_to(fixed[:,None,None],(n,m,4)).copy()
 z=(b.F>=1)&(b.F<=4)&cond
 np.maximum.at(g,(b.id[z],t[z],b.F[z]-1),b.g[z]-1)
 return g*100/bits(b.i)
def utility(b,tag,k,policy):
 t=tags(b,tag);cond=gate(b,k)
 enabled=(b.F<=0)|(cond&(b.F==policy[t]))
 x,w=b.choose(np.where(enabled,cond.astype(int),1e6));old=b.choose(np.where(b.F<=0,0.,1e6))[1]
 val=b.base-x
 return dict(i=b.i,gain=b.pc(val),debit=b.pc(cond[w]),moved=b.pc(val[b.F[w]>0]),actual=int((b.F[w]>0).sum()),R=b.pc(b.R[old]-b.R[w]),D=b.pc(b.D[old]-b.D[w]),first=b.pc(val[b.fr[b.j0]==0]),fallback=b.pc(val[b.F[w]<=0]))
def test0(tag):
 rows=[]
 for k in range(6):
  p=[cell(bank(i),tag,k)for i in range(4)]
  for fold in [[0,1],[2,3],[0,2],[1,3],[0,1,2,3]]:
   x=Search(np.concatenate([p[i]for i in fold])/len(fold));policy=x.solve()+1
   for i in range(4):
    d=utility(bank(i),tag,k,policy)
    assert abs(d['gain']-np.sum(np.take_along_axis(p[i],(policy-1)[None,:,None],2).max(1)))<1e-7
    rows.append(dict(tag=tag,y=k,fold=''.join(map(str,fold)),inside=int(i in fold),map=''.join(map(str,policy)),opt=x.best,bestconst=x.uniform,free=x.free,**d))
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(test0,['E','S','C','T','K','M','P','H']))
 write('relay',sum(r,[]))
 for u in r:
  print(u[0]['tag'],[[round(np.mean([x['gain']for x in u if x['y']==k and x['fold']in obs and x['inside']==inside]),4)for k in range(6)]for obs,inside in [(['0123'],1),(['01','23'],0),(['02','13'],0)]],flush=True)
