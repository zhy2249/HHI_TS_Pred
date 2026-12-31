from twelve import *
import numpy as np
from math import log
def load12(part):
 exp={v['i']:v for v in tab11('verified_'+part)if v['label']=='Pulse8'}
 for i,x in exp.items():
  a=np.fromfile(work12/f'{i}.signal',dtype='f8').reshape(49,56*57+1)
  assert int(a[:,-1].sum())==int(x['active'])
  h=a[:,56:-1].reshape(49,56,56)
  yield i,a[:,:56],h+np.tril(h,-1).swapaxes(-1,-2)
def total():
 a=np.zeros((49,56));b=np.zeros((49,56,56))
 for i,d,h in load12('train'):a+=d;b+=h
 return a,b
def design(a,b):
 names=[];weights=[]
 # Trials in causal recurrence coordinates.
 def fit(name,cols,groups,reg=.02):
  B=np.zeros_like(a)
  for g in groups:
   C=np.asarray(cols,dtype='f8');d=C@a[g].sum(0);h=C@b[g].sum(0)@C.T
   u=np.linalg.solve(h+np.diag(np.diag(h)*reg+8.),d);B[g]=C.T@u
  names.append(name);weights.append(B)
 z=np.eye(56)
 split=[[k]for k in range(49)];global0=[list(range(37)),list(range(37,49))]
 for j in range(7):
  seq=z[8*j:8*(j+1)]
  for name,C in [('truth',seq[:1]),('forecast',seq[1:5]),('sum',[seq[1:5].sum(0)]),('raw',[seq[0],seq[1:5].sum(0)]),('paths',seq[:5]),('anchor',seq[:6]),('all',seq)]:
   fit(name+'_'+str(4**j),C,split)
 for name,ks in [('lag',[z[6]]),('init',[z[7]]),('diff',[z[6],z[7]]),('drift',[z[8*i+5]for i in range(7)]),('innov',[z[8*i]for i in range(7)]),('aggregate',[z[8*i+1:8*i+5].sum(0)for i in range(7)]),('dual',[u for i in range(7)for u in (z[8*i],z[8*i+1:8*i+5].sum(0))]),('levels',[z[8*i+j]for j in range(5)for i in range(7)]),('series',[z[8*i+j]for j in range(6)for i in range(7)]),('full',[z[8*i+j]for j in range(6)for i in range(7)]+[z[6],z[7]])]:
  fit(name,ks,split);fit(name+'_common',ks,global0)
  if name in ('full','levels','dual'):
   for r in [.1,.5]:fit(name+'r'+str(r),ks,split,r)
 return names,np.stack(weights)
def test():
 d,h=total();labels,rows=design(d,h);pts=[];gate=[]
 for i,a,b in load12('select'):
  v=co[i];scale=100/int(v['bits'])/log(2.)
  y=np.einsum('ijk,jk->ij',rows,a)*scale
  z=np.einsum('ijk,jkl,ijl->ij',rows,b,rows)*scale
  for j,name in enumerate(labels):
   gain=y[j]-.5*z[j]
   pts.append(dict(i=i,name=name,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],num=y[j].sum(),den=z[j].sum(),regular=gain[:37].sum(),ep=gain[37:].sum(),total=gain.sum()))
   if name in ('dual','full','lag','init','levels','aggregate','drift','fullr0.1'):
    for k,g in enumerate(gain):gate.append(dict(i=i,cfg=v['cfg'],seq=v['seq'],task=k,name=name,gain=g))
 agg=report(pts,['num','den','regular','ep','total'],['name']);save12('curves',agg);save12('curve_points',pts)
 save12('curve_tasks',report(gate,['gain'],['name','task']))
 with (work12/'probes.npz').open('wb')as f:np.savez_compressed(f,labels=labels,rows=rows,d=d,h=h);f.flush();os.fsync(f.fileno())
 for c in ['LB','RA']:
  print(c,*[(q['name'],round(q['total'],5),round(q['ep'],5))for q in sorted([r for r in agg if r['cfg']==c],key=lambda x:-x['total'])[:6]])
if __name__=='__main__':test()

