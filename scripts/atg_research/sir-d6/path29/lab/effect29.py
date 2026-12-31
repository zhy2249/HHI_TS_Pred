from twentynine import *
from statistics import median
def report29(save=True):
 values=tab29('times');summary=tab29('bd_summary')
 app=['Current','567','Joint27','Lite28','Lean29','Core29','Duo29']
 raw={c:by([z for z in r if z['cycle']!='0'],lambda u:u['label'])for c,r in by(values,lambda a:a['cid']).items()}
 def point(n,base,c,drop):
  def t(m):return median(float(v['cpu'])for v in raw[c][m]if int(v['cycle'])!=drop)
  return 100*t(n)/t(base)
 def agg(n,base,cfg,drop=0):
  return mean(point(n,base,c,drop)for c in raw if cfg in ('all',raw[c][n][0]['cfg']))
 def gain(n,cfg):
  return -float(next(a['bd_611_pct']for a in summary if a['label']==n and a['ref']=='Current' and a['scope']==('LB7'if cfg=='LB'else'RAC')))
 def ratio(n,cfg,d):return gain(n,cfg)*(agg('567','Current',cfg,d)-100)/gain('567',cfg)/(agg(n,'Current',cfg,d)-100)*100
 paid=[]
 for n in app[3:]:
  for cfg in ('LB','RA','all'):
   a=agg(n,'Current',cfg);b=agg('567','Current',cfg);p=agg('Joint27','Current',cfg)
   v=[agg(n,'567',cfg,i)for i in range(1,8)]
   wins=sum(float(z['cpu'])<float(q['cpu'])for c in raw for z,q in zip(raw[c][n],raw[c]['567'])if cfg in ('all',z['cfg']))
   results=dict(label=n,cfg=cfg,time=a,old=p,ref=b,removed=100*(p-a)/(p-100),delta=a-b,direct=agg(n,'567',cfg),vsLite=agg(n,'Lite28',cfg),wins=wins,low=min(v),high=max(v))
   if cfg!='all':
    t=[ratio(n,cfg,i)for i in range(1,8)]
    g=ratio(n,cfg,0)
    inv=next(q for q in tab29('unit')if q['label']==n and q['cfg']==cfg)
    assert abs(float(inv['unitTime'])-g)<1e-7
    results.update(unit=g,minimum=min(t),maximum=max(t),unitB=inv['unitROM'])
   else:results.update(unit='',minimum='',maximum='',unitB='')
   paid.append(results)
 if save:save29('effect',paid)
 else:assert tab29('effect')==[{k:str(v)for k,v in z.items()}for z in paid]
 return paid
if __name__=='__main__':
 for r in report29():print(r['label'],r['cfg'],*[round(r[k],4)for k in ('time','removed','delta','direct')])

