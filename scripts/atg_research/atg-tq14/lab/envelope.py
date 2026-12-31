from lanes import *
c=ct.CDLL(str(root/'lab/bounds.so'));cost=c.envelope;cost.restype=None
def one(i):
 b=Batch(i);m,s,*_=get(b,'best')
 z=[];I=H(b.I);m=H(m);s=H(s)
 for tag in ('N','R'):
  table=H(np.load(data/'banks.npz')[tag]);r=np.zeros((len(b.l),5,18))
  cost(len(b.l),*ptr(b.l,b.x,b.w,b.d,b.k,b.r,m,s,I,table,r))
  q=r.sum(0);q[:,5:15]*=100/b.bits
  for k,t in enumerate(q):
   y=dict(zip('tiles extra all support K allNet supportNet KNet allRegret supportRegret KRegret reselect changeK0 changeK achieved one quarter tenth'.split(),t))
   for key in ['all','support','K','one','quarter','tenth']:y[key]/=y['tiles']
   z.append(dict(i=i,tag=tag,bound=['1','2','4','8','own'][k],**y))
 return z
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(one,range(32)))
 t=sum(r,[]);write('margin',t)
 u=average(t,'margin_mean',['tag','bound'],list(t[0])[3:])
 for x in u:
  if x['split']in ['LB8','L26','Q6']and (x['bound']=='own'or x['tag']=='N'):
   print(x['split'],x['tag'],x['bound'],np.round([x[k]for k in ['K','supportNet','KNet','supportRegret','KRegret','changeK0','changeK','achieved']],6))
