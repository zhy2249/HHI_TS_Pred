from portable33 import *
from statistics import median
def summary(save=True):
 rows=tab33('timing')
 arms=['Current','567']+sum(([k,'Small'+k] for k in ['Slim30','Byte30','Open30']),[])
 rom={'567':22235}
 for r in tab33('compression'):rom[r['label']]=int(r['original']);rom['Small'+r['label']]=int(r['fixed'])
 assert len(rows)==len({(r['label'],r['cid'],r['cycle'])for r in rows})==432
 assert all(int(r['frames'])==int(r['checked'])for r in rows)and sum(int(r['checked'])for r in rows)==14040
 clean=[];drop=[];sums=[];eff=[]
 for cid,w in by(rows,lambda x:x['cid']).items():
  header={k:w[0][k]for k in ('cid','seq','cfg','qp','start','core','frames')}
  assert len(w)==72 and all(all(a[k]==v for k,v in header.items())for a in w)
  a=by([t for t in w if t['cycle']!='0'],lambda v:v['label'])
  for n in arms:
   v=a[n];old=n.removeprefix('Small')
   assert sorted(int(r['order'])for r in v)==list(range(8)) and sorted(int(r['cycle'])for r in v)==list(range(1,9))
   assert len({r['app']for r in v})==len({r['stream']for r in v+a[old]})==1
   def sec(z,f='cpu',d=0):return median(float(p[f])for p in a[z]if int(p['cycle'])!=d)
   def ratio(k,f='cpu',d=0):return sec(n,f,d)/sec(k,f,d)*100
   for d in range(1,9):
    drop.append(dict(**header,label=n,drop=d,time=ratio('Current',d=d),vs567=ratio('567',d=d),vsOld=ratio(old,d=d)))
   win=sum(float(u['cpu'])<float(p['cpu']) for u,p in zip(v,a[old])if p['cycle']==u['cycle'])
   clean.append(dict(**header,label=n,seconds=sec(n),time=ratio('Current'),vs567=ratio('567'),vsOld=ratio(old),wins=win,wall=ratio('Current','wall'),application=ratio('Current','secs'),kib=max(int(x['kib'])for x in v)))
 def gain(n,cfg):
  e,=[x for x in tab33('bd_summary')if x['scope']==('LB7'if cfg=='LB'else'RAC') and x['ref']=='Current'and x['label']==n.removeprefix('Small')]
  return -float(e['bd_611_pct'])
 for cfg in ('LB','RA','all'):
  def agg(n,d=0,k='time'):
   v=[x[k]for x in (drop if d else clean)if cfg in ('all',x['cfg'])and x['label']==n and x.get('drop',0)==d]
   assert len(v)==(6 if cfg=='all'else 3)
   return mean(v)
  for n in arms:
   q=[x for x in clean if x['label']==n and cfg in ('all',x['cfg'])]
   def spread(k):return [agg(n,d,k)for d in range(1,9)]
   t=agg(n);u=agg(n.removeprefix('Small'))
   row=dict(cfg=cfg,label=n,n=len(q),time=t,vsOld=agg(n,0,'vsOld'),removed=100*(u-t)/(u-100)if u!=100 else '',vs567=agg(n,0,'vs567'),lo=min(spread('time')),hi=max(spread('time')),oldLo=min(spread('vsOld')),oldHi=max(spread('vsOld')),wins=sum(r['wins']for r in q),better=sum(r['vsOld']<100 for r in q),worst=max(r['time']for r in q),wall=agg(n,0,'wall'),application=agg(n,0,'application'))
   sums.append(row)
   if n=='Current'or cfg=='all':continue
   ratio=gain(n,cfg)/gain('567',cfg)
   def unit(d=0):return 100*ratio*(agg('567',d)-100)/(agg(n,d)-100)
   seq=[unit(d)for d in range(1,9)]
   eff.append(dict(cfg=cfg,label=n,gain=gain(n,cfg),time=t,rom=rom[n],unitTime=unit(),lo=min(seq),hi=max(seq),unitROM=100*ratio*rom['567']/rom[n],goalTime=100+ratio*(agg('567')-100),goalROM=ratio*rom['567']))
 for k,z in [('time_points',clean),('drop',drop),('time_summary',sums),('unit',eff)]:
  if save:save33(k,z)
  assert tab33(k)==[{u:str(v)for u,v in x.items()}for x in z]
 return sums,eff
if __name__=='__main__':
 for block in summary():
  for r in block:print(r['label'],r['cfg'],*[str(k)+'='+str(round(r[k],3))for k in ['time','vsOld','wins','unitTime','lo','hi','unitROM']if k in r])

