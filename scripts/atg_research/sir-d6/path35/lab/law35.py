from thirtyfive import *
import numpy as np
from pack24 import deposit
def read35(part):
 v=tab35('moment_'+part);fresh={x['i']:x for x in tab28('latent_'+part)}
 assert len(v)==len(fresh)
 m=np.fromfile(work35/(part+'.g'),'<f8').reshape(len(v),6,40,40)
 for data,r in zip(m,v):
  assert fresh[r['i']]['digest']==r['teacher']
  assert np.allclose(data[:,0,37]/64,[int(r[f'n{k}'])for k in range(2,8)],rtol=1e-10)
  if part=='select':
   for p,k,t in [('1','base','bits'),('3','digest','payload')]:
    known,=[x for x in tab35('feedback_P16e1')if x['plan']==p and x['shift']=='0'and x['i']==r['i']]
    assert known['digest']==r[k]and r[t]==known['payload']
 return v,m
chart={'Base':[24],'Pair':[1,24],'Immediate':[1,2,3,24],'Entry':list(range(1,8))+[24],'Latent':list(range(1,16))+[24],'All':list(range(1,32))}
slopes={'share':[[1]*6],'line':[[1]*6,[0,1,2,3,4,5]],'fork':[[1]*6,[0,1,1,1,1,1]],'shelf':[[1]*6,[0,1,2,2,2,2]],'full':np.eye(6,dtype=int).tolist()}
def fit(a,fields,slope,local,truth):
 cols=chart[fields];base=[0]+list(range(32,32+local))
 st=slopes[slope];nb=len(base);rank=len(st);L=6*nb+rank*len(cols)
 shapes=np.zeros((6,34,L));normal=np.zeros((L,L));rhs=np.zeros(L)
 for k in range(6):
  Q=shapes[k]
  Q[base,k*nb:(k+1)*nb]=np.eye(nb)
  for n,z in enumerate(st):
   ix=6*nb+n*len(cols)
   Q[cols,ix:ix+len(cols)]=np.eye(len(cols))*z[k]
  normal+=Q.T@a[k,:34,:34]@Q
  rhs+=Q.T@(a[k,:34,34]+truth*a[k,:34,35]+(1-truth)*a[k,:34,36])
 raw=np.linalg.solve(normal+np.eye(L)*(64*64*24),rhs)
 exact=shapes@raw;rounded=shapes@np.rint(raw)
 assert np.abs(rounded).max()<32767 and np.abs(exact).max()<32767
 return exact,rounded,L
def compare(save=True):
 _,train=read35('train');items,dev=read35('select')
 a=train.sum(0);roll=[];params=[];names=[]
 scale=np.log(2)/4096**2
 def aggregate(cost,cfg):
  table=by([i for i,x in enumerate(items)if co[x['i']]['cfg']==cfg],lambda i:co[items[i]['i']]['seq'])
  return mean(mean(100*float(cost[i])/int(co[items[i]['i']]['bits'])for i in w)for w in table.values())
 for family in chart:
  for law in slopes:
   for local,truth in [(1,.25),(1,1.),(0,.25),(2,.25)]:
    if local!=1 and law not in ('share','line','full'):continue
    if family=='All' and law!='full':continue
    z,q,count=fit(a,family,law,local,truth)
    key=family+'_'+law+str(local)+('y'if truth==1.else't')
    def score(u):
     x=np.zeros((6,40));x[:,:34]=u;x[:,34]=-1
     diff=np.einsum('ka,nkab,kb->nk',x,dev,x)
     linear=(dev[:,:,:,35]*x[None]).sum(2)
     return scale*(linear-.5*diff).sum(1)
    roll.append(dict(label=key,fields=family,rule=law,raw=local,truth=truth,params=count,max=abs(q).max(),lb=aggregate(score(q),'LB'),ra=aggregate(score(q),'RA'),contLB=aggregate(score(z),'LB'),contRA=aggregate(score(z),'RA')))
    if local==1 and truth==.25 and (law in ('share','line','full')or family in ('Entry','Latent')):
     params.append(q.astype('<i2'));names.append(dict(id=len(names),label=key,params=count))
 raw=b''.join(x.tobytes()for x in params)
 if save:save35('projection',roll);save35('formula',names);deposit(work35/'formula.i16',raw)
 assert (work35/'formula.i16').read_bytes()==raw
 assert tab35('projection')==[{k:str(v)for k,v in u.items()}for u in roll]
 if save:
  for x in roll:
   if x['truth']==.25 and x['raw']==1:print(x['label'],x['params'],round(x['lb'],5),round(x['ra'],5))
if __name__=='__main__':compare()
