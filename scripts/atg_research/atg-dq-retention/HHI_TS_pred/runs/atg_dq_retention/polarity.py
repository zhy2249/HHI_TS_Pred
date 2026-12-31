import itertools
from hold import *
from collections import defaultdict
from digest import visits
from pathlib import Path
def score(k):
  p=R/'control2'/k
  assert sha(p/'paths.csv')==sha(R/'validation'/k/'paths.csv')
  h=jsonfile(p/'receipt.json')
  assert sha(p/'twins.csv')==h['twins'] and sha(p/'trial.bin')==cat[k]['sha256']
  inputs=defaultdict(set)
  f=(p/'twins.csv').open()
  raw=[];M=[];offset=0
  for v,a in visits(k,'control2',True):
     q=a[a[:,2]<=3];m=len(q)
     x=np.loadtxt(list(itertools.islice(f,m)),delimiter=',',ndmin=2,dtype='i8')
     assert len(x)==m and np.all(x[:,0]==int(v['visit']))
     lam=float(v['lambda']);vis=(x[:,1]+x[:,2]>0)
     C=np.column_stack([q[:,23],x[:,3:8]])/lam+q[:,24:25]/32768
     b=C[:,0].min();g=b-C
     s=g[:,1:3].max(1)
     solo=g[:,3:5].max(1)
     # candidate-dependent choice, activation defined after decoding the integer levels
     two=np.where(vis,np.maximum(g[:,0]-1,s-2),g[:,0])
     pick=np.where(vis,s-1,g[:,0])
     inc=np.where(vis,np.maximum(g[:,0]-1,solo-2),g[:,0])
     t=(b,g[:,1].max(),g[:,2].max(),s.max(),max(0.,s.max()),two.max(),pick.max(),solo.max(),inc.max(),g[:,5].max())
     i=int(v['id'])
     if t not in inputs[i]:
        inputs[i].add(t)
        raw.append(dict(visit=v['visit'],id=i,offset=offset,n=m,lam=lam))
        M.append(np.column_stack([vis,q[:,24],q[:,23],x[:,3:8]]));offset+=m
  assert not f.readline();f.close()
  for r in raw:r['weight']=1/len(inputs[r['id']])
  save(p/'pol.csv',raw)
  np.savez_compressed(p/'pol.npz',cols=np.vstack(M).T)
  s=np.array([np.mean(list(q),axis=0)for q in inputs.values()])
  pct=100*s.sum(0)/int(cat[k]['bits'])
  return dict(case=k,n=len(s),bits=cat[k]['bits'],plus=pct[1],minus=pct[2],oracleSign=pct[3],oracleAll=pct[4],paid=pct[5],paidSign=pct[6],newOracle=pct[7],newPaid=pct[8],marginal=pct[9])
if __name__=='__main__':
 a=[score(k)for k in hold];save(R/'polarity.csv',a)
