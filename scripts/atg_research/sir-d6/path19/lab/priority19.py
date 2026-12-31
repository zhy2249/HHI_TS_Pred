from nineteen import *
import math
fields=['cold','host','raw','mean','previous','cost','div','host_match','current_match','advance','first','cells']
def aggregate(part):
 x=tab19('scope_'+part);u=tab19('digest_'+part)
 assert set(v['i']for v in u)=={k for k in co if co[k]['part']==part}
 if part=='select':
  ref={r['i']:r for r in tab18('verified_select')if r['label']=='Wave18'}
  assert all(v['digest']==ref[v['i']]['digest']for v in u)
 clips=by([co[v['i']]for v in u],lambda m:(m['cfg'],m['seq']))
 seq={k:len([p for p in clips if p[0]==k])for k in ('LB','RA')}
 den={r['i']:len(g)*seq[cfg] for (cfg,_),g in clips.items()for r in g}
 out=[];keys=('visits','baseline','wave','host','raw','mean','previous','div','match','end','first','cells')
 s={}
 for i,v in by(x,lambda v:v['i']).items():
  b=co[i];n=int(b['regular'])+int(b['ep']);p=100/(int(b['bits'])*den[i]);w=100/(n*den[i])
  for a,z in by(v,lambda y:y['kind']).items():
   assert sum(int(t['n'])for t in z)==n
   if part=='select':assert abs(sum(float(t['cost'])for t in z)-float(ref[i]['cost']))<.0001
   for q in z:
    task=int(q['task']);kind=int(a);idx=int(q['id'])
    if kind==0:assert task==idx
    r=s.setdefault((b['cfg'],kind,idx),[0.]*len(keys))
    f=lambda k:float(q[k]);l=lambda k:(f(k)-f('cost'))*p
    y=[w*f('n'),p*f('cold'),l('cold'),l('host'),l('raw'),l('mean'),l('previous'),p*f('div'),w*f('host_match'),w*f('advance'),w*f('first'),w*f('cells')/100]
    for j,u0 in enumerate(y):r[j]+=u0
 for (cfg,k,i),v in sorted(s.items()):out.append(dict(cfg=cfg,kind=k,id=i,**dict(zip(keys,v))))
 save19(part+'_scores',out)
 for cfg in ('LB','RA'):
  print(part,cfg)
  z=sorted([a for a in out if a['cfg']==cfg and a['kind']==0],key=lambda r:-r['visits'])
  names=['visits','first','end','wave','host','raw','previous','div','match','cells']
  print('id',' '.join(names))
  for v in z[:12]:print(v['id'],*['%.4f'%v[j]for j in names])
  print('sum',*['%.4f'%sum(v[j]for v in z)for j in names])
 return out
if __name__=='__main__':
 for part in sys.argv[1:]:aggregate(part)
