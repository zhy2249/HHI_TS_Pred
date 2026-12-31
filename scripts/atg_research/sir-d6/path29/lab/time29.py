from twentynine import *
from statistics import median
def summary(save=True):
 methods=['Current','567','Joint27','Lite28']+[a['name']for a in tab29('cards')]
 curves={a:(a)for a in methods}
 rom={'567':22235,'Joint27':42116,'Lite28':23156,**{z['name']:int(z['full'])for z in tab29('cards')}}
 rows=tab29('times')
 assert len(rows)==336 and len(set((r['cid'],r['cycle'],r['label'])for r in rows))==336
 assert sum(int(r['checked'])for r in rows)==10920 and all(r['checked']==r['frames']for r in rows)
 points=[];drop=[];summs=[];eff=[]
 for k,g in by(rows,lambda w:w['cid']).items():
  assert len(g)==56
  d=by([v for v in g if v['cycle']!='0'],lambda z:z['label'])
  meta={t:g[0][t]for t in ('cid','cfg','seq','qp','frames','start','core')}
  assert all(all(v[t]==meta[t]for t in meta)for v in g)
  def runtime(name,q='cpu',omit=0):return median(float(v[q])for v in d[name]if int(v['cycle'])!=omit)
  for name in methods:
   a=d[name];assert len(a)==7 and sorted(int(r['order'])for r in a)==list(range(7))
   assert len({r['app']for r in a})==len({r['stream']for r in a})==1
   ratio=lambda y,w='cpu',z=0:runtime(name,w,z)/runtime(y,w,z)*100
   wins=sum(float(q['cpu'])<float(b['cpu'])for q,b in zip(a,d['Joint27'])if q['cycle']==b['cycle'])
   secs=runtime(name)
   v=[ratio('Joint27','cpu',j)for j in range(1,8)]
   for j,u in enumerate(v,1):drop.append(dict(**meta,label=name,drop=j,vs27=u,time=ratio('Current','cpu',j)))
   points.append(dict(**meta,label=name,seconds=secs,time=ratio('Current'),vs27=ratio('Joint27'),vs567=ratio('567'),vsLite=ratio('Lite28'),wall=ratio('Current','wall'),appTime=ratio('Current','secs'),low=min(v),high=max(v),wins=wins,peak=max(int(q['kib'])for q in a)))
 for cfg in ('LB','RA','all'):
  for label in methods:
   a=[r for r in points if r['label']==label and cfg in ('all',r['cfg'])]
   v=[mean(t['vs27'] for t in drop if t['label']==label and cfg in ('all',t['cfg'])and t['drop']==j)for j in range(1,8)]
   row=dict(cfg=cfg,label=label,n=len(a),**{t:mean(r[t]for r in a)for t in ('time','vs27','vs567','vsLite','wall','appTime')},best=min(u['time']for u in a),worst=max(u['time']for u in a),wins=sum(u['wins']for u in a),better=sum(u['vs27']<100 for u in a),low=min(v),high=max(v))
   summs.append(row)
   if save:print(cfg,label,*[round(row[k],4)for k in ('time','vs27','worst','wins','better')])
   if cfg=='all'or label=='Current':continue
   def gain(l):
    z,=[q for q in tab29('bd_summary')if q['label']==curves[l]and q['ref']=='Current'and q['scope']==('LB7'if cfg=='LB'else 'RAC')]
    return -float(z['bd_611_pct'])
   base,=[q for q in summs if q['cfg']==cfg and q['label']=='567']
   r=gain(label)/gain('567')
   eff.append(dict(cfg=cfg,label=label,gain=gain(label),time=row['time'],rom=rom[label],unitTime=r*100*(base['time']-100)/(row['time']-100),unitROM=100*r*rom['567']/rom[label],goalTime=100+r*(base['time']-100),goalROM=r*rom['567']))
 for name,a in [('time_points',points),('time_summary',summs),('drop',drop),('unit',eff)]:
  if save:save29(name,a)
  else:assert tab29(name)==[{k:str(w)for k,w in v.items()}for v in a]
if __name__=='__main__':summary()
