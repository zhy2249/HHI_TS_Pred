from out35 import *
def report(save=False):
 raw=read35('timing');costs=read35('ctc')
 assert len(raw)==len(set((v['cid'],v['cycle'],v['label'])for v in raw))==252
 assert sum(int(v['checked'])for v in raw)==8190
 src={(v['cid'],v['label']):v for v in costs}
 for x in raw:
  r=src[x['cid'],x['label']]
  assert r['decoder']==x['app'] and r['stream']==x['stream'] and x['frames']==x['checked']==r['frames']
 points=[];drop=[];summary=[];unit=[]
 table=read35('bd_summary')
 for i,z in by(raw,lambda r:r['cid']).items():
  assert len(z)==42
  meta={k:z[0][k]for k in ('cid','cfg','seq','qp','start','frames','core')}
  assert all(all(r[k]==v for k,v in meta.items())for r in z)
  P=by([r for r in z if r['cycle']!='0'],lambda r:r['label'])
  def sec(n,d=0,f='cpu'):return median(float(r[f])for r in P[n]if int(r['cycle'])!=d)
  for n in labels:
   assert sorted(int(r['order'])for r in P[n])==list(range(6))
   wins=sum(float(a['cpu'])<float(b['cpu'])for a,b in zip(P[n],P['Radius34'])if a['cycle']==b['cycle'])
   def metrics(d):
    a=sec(n,d)*100
    return dict(time=a/sec('Current',d),vsRadius=a/sec('Radius34',d),vs567=a/sec('567',d),vsPool=a/sec('Pool35',d))
   points.append(dict(**meta,label=n,seconds=sec(n),**metrics(0),wins=wins,wall=100*sec(n,f='wall')/sec('Current',f='wall'),appTime=100*sec(n,f='secs')/sec('Current',f='secs'),kib=max(int(x['kib'])for x in P[n])))
   for d in range(1,7):drop.append(dict(**meta,label=n,drop=d,**metrics(d)))
 def gain(n,c):
  row,=[r for r in table if r['label']==n and r['ref']=='Current'and r['scope']==('LB7'if c=='LB'else 'RAC')]
  return -float(row['bd_611_pct'])
 for cfg in ['LB','RA','all']:
  def keep(v,n):return cfg in ('all',v['cfg'])and v['label']==n
  def val(n,k='time',d=0):
   z=[r[k]for r in (drop if d else points) if keep(r,n)and r.get('drop',0)==d]
   assert len(z)==(6 if cfg=='all'else 3);return mean(z)
  for n in labels:
   v=[r for r in points if keep(r,n)]
   leave=[val(n,'vsRadius',j)for j in range(1,7)]
   summary.append(dict(cfg=cfg,label=n,n=len(v),**{k:val(n,k)for k in ('time','vs567','vsRadius','vsPool','wall','appTime')},lo=min(leave),hi=max(leave),worst=max(x['time']for x in v),wins=sum(x['wins']for x in v),quicker=sum(x['vsRadius']<100 for x in v)))
   if n=='Current'or cfg=='all':continue
   g=gain(n,cfg)/gain('567',cfg)
   def efficiency(j):return 100*g*(val('567','time',j)-100)/(val(n,'time',j)-100)
   sens=[efficiency(j)for j in range(1,7)]
   rom=22235 if n=='567'else 26540 if n=='Radius34'else int(next(x['fixed']for x in read35('cards')if x['label']==n))
   unit.append(dict(label=n,cfg=cfg,gain=gain(n,cfg),time=val(n),rom=rom,unitTime=efficiency(0),lo=min(sens),hi=max(sens),unitROM=g*22235/rom*100,maxTime=100+g*(val('567')-100),maxROM=g*22235))
 for k,u in [('time_points',points),('time_summary',summary),('drop',drop),('unit',unit)]:send35(k,u,save)
 return summary,unit
if __name__=='__main__':
 for rows in report(True):
  for v in rows:
   print(v['label'],v['cfg'],*[round(v[k],4)for k in ('time','vsRadius','unitTime','unitROM','lo','hi')if k in v])

