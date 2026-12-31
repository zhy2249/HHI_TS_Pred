from lanes import *
import sys
libA=ct.CDLL(str(root/'lab/ring.so'));arc=libA.arc;arc.restype=None
def score(b,m,s,opts,mask):
 alp=H([a for a,t in opts]);direc=H([t for a,t in opts]);z=np.zeros((len(b.l),len(opts),11))
 m=H(m);s=H(s)
 arc(len(b.l),*ptr(b.l,b.x,b.w,b.d,b.k,b.r,m,s),len(alp),*ptr(alp,direc),mask,*ptr(z))
 return z
def one(i):
 opts=[(0,1)]+list(it.product([1,2,4,8,12,16],[1,-1]))
 b=Batch(i);m,s,y,r=get(b,'best');v=score(b,m,s,opts,3)
 baseR=np.add.reduceat(r,b.e-b.l)
 res=[]
 assert np.abs(v[:,0,0:2]).max()<1e-6
 for (a,d),z in zip(opts,np.moveaxis(v,1,0)):
  h=z[:,0];act=z[:,6]
  assert np.all(h>=z[:,1]-1e-7)
  # alpha=1: signed permutation. If prices uniform, every full orbit preserves the min squared distance.
  res.append(dict(i=i,alpha=a,direction=d,gain=pct(i,h.sum()),raw=pct(i,z[:,1].sum()),R=pct(i,(baseR-act).sum()),first=pct(i,h[b.p==0].sum()),pos=pct(i,z[:,7].sum()),neg=pct(i,z[:,8].sum()),different=int(z[:,2].sum()),support=int(z[:,3].sum()),K=int(z[:,4].sum()),eligible=int(z[:,5].sum()),tested=int(z[:,9].sum()),hits=int(z[:,10].sum())))
 return res
if __name__=='__main__':
 ii=list(range(32))if 'all'in sys.argv else list(range(4))+ids('learn')
 with ProcessPoolExecutor(3)as ex:out1=list(ex.map(one,ii))
 write('ring',sum(out1,[]))
 for q in zip(*out1):
  print(q[0]['alpha'],q[0]['direction'],np.round([np.mean([y[v]for y in X])for X in [q[:4],q[6:]if 'all'in sys.argv else q[4:]]for v in ['gain','raw','pos']],5))
