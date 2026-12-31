from eight import *
import numpy as np
names='bias old_versus_now group_versus_now tree_versus_now last_update correction count local alternate alt_frequency price_position predecessor axis full'.split()
features=[[0,1],[4],[5],[6],[7],[2,3],[8],[9,10],[12,13,14,15,16,17],[12,14],[4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19],[11,18,19],[24,25],list(range(28))]
def run():
 z=np.loadtxt(tb8/'invoice_train.csv',delimiter=',',skiprows=1).reshape(-1,32,441)
 assert len(z)==77 and all(co[str(int(q[0,0]))]['part']=='train'for q in z)
 v=z.sum(0);g=v[:,7:35];h=np.zeros((32,28,28))
 for i in range(28):
  for j in range(i+1):h[:,i,j]=h[:,j,i]=v[:,35+i*(i+1)//2+j]
 model=np.zeros((14,32,28))
 for n,x in enumerate(features):
  b=h[:,x][:,:,x]
  w=np.linalg.solve(b+48*np.eye(len(x)),g[:,x,None])[:,:,0]
  model[n][:,x]=np.clip(w,-3,3)
 with (work8/'fee.w').open('wb')as f:model.tofile(f);f.flush();os.fsync(f.fileno())
 save8('fee_model',[dict(method=names[j],cell=k,**{'w'+str(i):a[i]for i in range(28)})for j in range(14)for k,a in enumerate(model[j])])
def collect():
 a=[]
 for (i,j),v in by(tab8('invoice_price'),lambda r:(r['i'],int(r['variant']))).items():
  u=co[i];assert len(v)==8 and u['part']=='select'
  value=lambda k:sum(float(r['gain'])for r in v if int(r['stage'])in k)*100/int(u['bits'])
  a.append(dict(i=i,seq=u['seq'],cfg=u['cfg'],method=names[j],gain=value(range(8)),sig=value([0]),gt1=value([1]),other=value(range(2,8))))
 assert len(a)==25*14
 save8('fee_points',a)
 z=report(a,['gain','sig','gt1','other'],['method'])
 for u in z:
  d=[r['gain'] for r in a if r['method']==u['method']and r['cfg']==u['cfg']]
  u.update(win=sum(q>0 for q in d),worst=min(d),best=max(d))
 save8('fee_summary',z)
 for name in names:print(name,*[round(r[k],5)for r in z if r['method']==name for k in ['gain','sig','gt1']])
if __name__=='__main__':run()if len(sys.argv)==1 else collect()
