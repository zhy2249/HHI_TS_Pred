from twelve import *
import numpy as np
def summaries(write=True):
 def emit(tag,rows):
  if write:save12(tag,rows)
  else:assert tab12(tag)==[{k:str(v)for k,v in r.items()}for r in rows],tag
 q=[]
 for part in ['train','select','check']:
  src=tab12('verified_'+part)
  for label,rows in by(src,lambda r:r['label']).items():
   row=dict(label=label,sample=part,count=len(rows),sources=len(set(co[r['i']]['seq']for r in rows)))
   for f in 'n frames active paths published raw converted links'.split():row[f]=sum(int(u[f])for u in rows)
   q.append(row)
 emit('verification',q);q=[]
 for name in ['567','A4','Pulse4','Pulse8','Axis4','Axis8']:
  def val(scope):return float(next(r for r in tab12('bd_summary')if r['label']==name and r['ref']=='Current'and r['scope']==scope)['bd_611_pct'])
  lb,c,e,ra=[val(x)for x in ['LB7','LBC','LBE','RAC']]
  assert abs(lb-(4*c+3*e)/7)<1e-8
  q.append(dict(label=name,lb=lb,c=c,e=e,ra=ra,common=ra-c,mix=c-lb,gap=ra-lb,left_lb=3+lb,left_ra=3+ra))
 emit('split',q)
 z=[]
 for v in tab12('sources_ctc'):
  i=v['i'];a=next(x for x in tab12('panel')if x['cid']==i)
  assert a['source']==v['src']and v['frames']==a['frames']
  z.append(dict(cid=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],frames=v['frames'],raw=v['n'],sign_path=v['raw'],source=v['src'],reader=v['app'],log=v['log']))
 emit('captures',z)
 a=[dict(label=r['label'],cfg=r['cfg'],seq=r['seq'],qp=r['qp'],nominal=r['gain'],file=r['file'],diff=float(r['file'])-float(r['gain']))for r in tab12('fee_points')if r['sample']=='ctc']
 emit('residual_budget',a)
 if write:print(q[-1])
if __name__=='__main__':summaries()

