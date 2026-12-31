from orbit import *
def codes(b):
 k=b.K;u=b.U;v=b.V;s=b.S
 return dict(E=s*0,S=s,O=v%4,C=(v//2%2)*4+s,A=(u//2%2)*4+s,T=((v-u)//2%2)*4+s,K=k%2*4+s,X=(u-k)%4+4*((k//2)%2),B=(k>3)*4+s,H=(k>1)*8+(v//2%2)*4+s,L=(b.l>15)*8+(v//2%2)*4+s,N=((u>k)*2+(k>3))*8+(v//2%2)*4+s)
def context(b,label):
 # Common feature visible and constant across the candidates in each TU
 raw=b.T;typ=np.select([raw==0,raw<4],[0,1],2)
 scale=np.rint(np.log2(b.size)).astype(int)
 if label==0:return raw*0
 if label==1:return typ
 if label==2:return typ*3+np.searchsorted([5,7],scale)
 if label==3:return typ*3+np.searchsorted([34,40],b.Q)
 if label==4:return (typ*3+np.searchsorted([5,7],scale))*3+np.searchsorted([34,40],b.Q)
 if label==5:return (raw*3+np.searchsorted([5,7],scale))*3+np.searchsorted([34,40],b.Q)
def upper(b,tag,band,act):
 g=codes(b)[tag];m=int(g.max()+1);j=b.inc[:,act]
 p=np.full((b.n,m,j.shape[1]),-1e12)
 np.maximum.at(p,(b.own,g),j)
 L=p.min(2).max(1);U=p.max(2).max(1)
 assert np.all(L<=1e-8)and np.all(U>=-1e-8)
 c=context(b,band);assert np.all(c==c[b.start][b.own])
 a=np.maximum(0,p-L[:,None,None]);vv=np.zeros((c.max()+1,m,j.shape[1]))
 np.add.at(vv,c[b.start],a);xx=vv.argmax(2)
 bonus=L.sum()+vv.max(2).sum()
 w=xx[c,g];sel=b.mx(j[np.arange(len(w)),w]);gain=sel.sum()
 assert gain<=min(U.sum(),bonus)+1e-6
 return dict(i=b.i,tag=tag,band=band,k=m,types=len(np.unique(c)),a=len(act),bottom=b.pc(L),free=b.pc(U),bound=pct(b.i,min(bonus,U.sum())),relax=pct(b.i,bonus),actual=pct(b.i,gain),joint=np.mean((a.max(2)>1e-9).sum(1)>1))
def one(i):
 b=Bank(i);r=[]
 for tag in codes(b):
  for band in range(6):
   for act in [[0,1],[0,1,2,3,4,6],list(range(7))]:
    r.append(upper(b,tag,band,act))
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(3)as e:r=list(e.map(one,range(4)))
 write('bound',sum(r,[]))
 for tag in ['E','S','C','K','X','H','N']:
  u=[v for v in zip(*r)if v[0]['a']==7 and v[0]['tag']==tag]
  print(tag,np.mean([[[a[k]for k in ['bound','actual']]for a in y]for y in u],1).round(4).T)
