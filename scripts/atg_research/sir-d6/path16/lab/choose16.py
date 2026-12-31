from stats16 import *
from coordinate16 import widths
fams=np.array([0,1,1,1,2,2,2,9,9,9,10,10,10,13,13,13,13,3,4,5,6,6,6,6,14,14,14,14,7,8,11,12,15,16,17,18,19])
lay=tab16('path_layout')+tab16('pressure_layout')+tab16('refine_layout')
rules=by(lay,lambda x:(x['key'],int(x['g'])))
def option():
 data=tab16('path_results')+tab16('force')+tab16('blend')
 ref={v['i']:v for v in tab16('gradient')if v['model']=='ref'}
 seqs=sorted(set(co[i]['seq']for i in ref))
 out=[]
 for name,cols in by(data,lambda q:q['model']).items():
  assert set(r['i']for r in cols)==set(ref)
  if name in ('F0','F1','P9','F8'):continue
  for g,k in enumerate(width):
   if not k:continue
   roles=np.flatnonzero(fams==g)
   cells=[]
   for row in cols:
    i=row['i'];v=co[i]
    gain=100*sum(float(ref[i]['t'+str(j)])-float(row['t'+str(j)]) for j in roles)/int(v['bits'])
    cells.append(dict(i=i,seq=v['seq'],cfg=v['cfg'],gain=gain))
   clips=report(cells,['gain'],['seq']);parts=report(cells,['gain'],[])
   r=rules[name,g];assert len(r)==k
   bits=sum(int(v['bits'])*(1<<int(v['conditions'])) for v in r if int(v['conditions']))
   edges=sum(int(v['conditions'])for v in r)
   traffic=sum((int(v['conditions'])+2*int(int(v['conditions'])>1))*int(v['active'])for v in r)
   a=dict(key=name,g=g,depth=edges,memory=bits/8+3.5*edges,load=traffic)
   for cfg in ['LB','RA']:
    b=[v['gain']for v in clips if v['cfg']==cfg]
    assert len(b)==4
    vals=np.array(b)
    a.update({cfg:vals.mean(),cfg+'var':vals.std(),cfg+'bad':vals.min()})
   out.append(a)
 return out
def combine():
 scores=option();save16('graded',scores);grp=by(scores,lambda v:v['g']);rows=[];decisions=[]
 for tag,payload,op,unc in [
    ('Z1',.0008,.003,.18),('Z2',.002,.006,.18),('Z3',.002,.010,.35),('Z4',.004,.020,.30),('Z5',.002,.020,.10),('Z6',.007,.030,.1)]:
  answer=[]
  for g,k in enumerate(width):
   if not k:continue
   def objective(v):
    cost=v['memory']*.001*payload+v['load']*op/6.e9
    risk=.5*unc*(v['LBvar']+v['RAvar'])
    return .25*(v['LB']+v['RA'])+.50*min(v['LB'],v['RA'])-risk-cost
   val=max(grp[g],key=objective)
   rows.extend([{**r,'key':tag,'plan':val['key']}for r in rules[val['key'],g]])
   decisions.append(dict(name=tag,payload=payload,traffic=op,risk=unc,**val))
   arr=np.fromfile(sig(val['key']),np.int8).reshape(-1,64)
   answer.append(arr[index[g]:index[g+1]])
  writearr(tag,np.concatenate(answer).tobytes())
 save16('mixed_layout',rows);save16('decisions',decisions)
 for k,v in by(decisions,lambda x:x['name']).items():
  print(k,*[round(sum(r[t]for r in v),6)for t in ['memory','LB','RA','depth']],round(sum(r['load']for r in v)/(8*785477190),5),' '.join(r['key']for r in v))
if __name__=='__main__':combine()
