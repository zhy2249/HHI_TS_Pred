from ledger import *
def one(i):
 b=Panel(i);out1=[]
 for tag,mask in [('TU',b.same),('CG',b.same&b.local),('four',b.same&(b.high//4==b.low//4))]:
  g=mask&(b.f<=3)
  m=b.J[b.choose(g)];imax=np.argsort(-m,kind='stable')
  for name,k in [('all',g),('sparse',g&(b.H>0)),('K',g&(b.dk!=0)),('tight',g&(b.M<=2)&(b.dk!=0))]:
   idx=np.flatnonzero(k)
   ii=idx[np.lexsort((idx,b.gap[idx],b.owner[idx]))]
   j=b.owner[ii];pos=np.arange(len(ii));start=np.maximum.accumulate(np.where(np.r_[True,np.diff(j)!=0],pos,0));rank=pos-start
   assert np.all(b.gap[ii]>=0)
   for mx,cap in [(1,.5),(1,1),(1,2),(1,4),(1,8),(2,2),(2,8),(4,8),(8,8),(10000,1e20)]:
    ok=(b.gap[ii]/32768<=cap)&(rank<mx)
    act=np.zeros(len(k),bool);act[ii[ok]]=True
    z=b.choose(act);hits=(b.J[z]>1.e-10);u=b.w@np.add.reduceat(act.astype(int),b.off)
    budget=np.maximum(0,np.minimum(b.w[imax],u-np.r_[0,np.cumsum(b.w[imax])[:-1]]))
    out1.append(dict(i=i,scope=tag,filter=name,slots=mx,cap=cap,all=b.pc(m),calls=u/b.w.sum(),uses=u,oracle_repricing=b.pc(b.J[z]),accepted=b.w@hits,omniscient=b.factor*(budget@m[imax]),rawPick=b.pc(b.J[b.choose(act,b.Jraw)]),later=b.pc(b.J[z]*(b.fr>0))))
 return out1
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(one,range(6)))
 write('rank',sum(r,[]))
 for x in zip(*r):
  if x[0]['scope']=='CG' and x[0]['filter']=='all':print(x[0]['slots'],x[0]['cap'],np.mean([[v[k]for k in ['calls','oracle_repricing','rawPick','omniscient']]for v in x],0).round(5))
