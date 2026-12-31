from twentytwo import *
from statistics import median
import math
drivers=['Current','567','Split21','Reuse22','Fuse22']
def analyze(save=True):
 z=tab22('paired')
 assert len(z)==330 and sum(int(r['checked'])for r in z)==10725
 assert len(tab22('proof'))==44 and sum(int(r['checked'])for r in tab22('proof'))==1424
 lab={'Current':'Current','567':'567','Split21':'Split21','Fuse22':'Split21','Reuse22':'Split21'}
 freq={k:22235 if k=='567' else 0 if k=='Current'else 47457 for k in drivers}
 raw=[r for r in z if r['cycle']!='0']
 out=[];sensitivity=[]
 for cid,u in by(raw,lambda r:r['cid']).items():
  assert len(u)==50 and len({a['core']for a in u})==1
  d=by(u,lambda r:r['label'])
  first=u[0]
  meta={k:first[k]for k in 'cid cfg seq qp start frames core'.split()}
  for k,a in d.items():
   assert sorted(int(b['order'])for b in a)==[0,0,1,1,2,2,3,3,4,4]
   assert sorted(int(b['cycle'])for b in a)==list(range(1,11))
   assert len({b['app']for b in a})==len({b['stream']for b in a})==1
   if k in ['Reuse22','Fuse22']:assert a[0]['stream']==d['Split21'][0]['stream']
   cpu=lambda l,w='cpu',drop=0:median(float(v[w])for v in d[l]if int(v['cycle'])!=drop)
   delta=[100*cpu(k,drop=j)/cpu('Split21',drop=j) for j in range(1,11)]
   relative=lambda ref:100*cpu(k)/cpu(ref)
   wins=sum(float(l['cpu'])<float(r['cpu']) for l,r in zip(a,d['Split21'])if l['cycle']==r['cycle'])
   out.append(dict(**meta,label=k,seconds=cpu(k),time=relative('Current'),vs567=relative('567'),vs21=relative('Split21'),wall=100*cpu(k,'wall')/cpu('Current','wall'),app=100*cpu(k,'secs')/cpu('Current','secs'),peak=max(int(v['kib'])for v in a),vs21low=min(delta),vs21high=max(delta),faster=wins))
   for j,v in enumerate(delta):
    sensitivity.append(dict(**meta,label=k,drop=j+1,vs21=v,time=100*cpu(k,drop=j+1)/cpu('Current',drop=j+1)))
 summary=[];eff=[]
 for cfg in ('LB','RA','all'):
  for k in drivers:
   w=[v for v in out if v['label']==k and cfg in ('all',v['cfg'])]
   rel=lambda key:mean(r[key]for r in w)
   l=[mean(r['vs21']for r in sensitivity if r['label']==k and r['drop']==j and cfg in ('all',r['cfg']))for j in range(1,11)]
   r=dict(cfg=cfg,label=k,points=len(w),**{key:rel(key)for key in ('time','vs567','vs21','wall','app','vs21low','vs21high')},slowest=max(v['time']for v in w),fastest=min(v['time']for v in w),wins=sum(v['faster']for v in w),pointsFaster=sum(v['vs21']<100.-1.e-10 for v in w),pairedMin=min(l),pairedMax=max(l))
   summary.append(r)
   print(cfg,k,round(r['time'],3),round(r['vs21'],3),round(r['slowest'],3),r['wins'],r['pointsFaster'])
   if cfg!='all'and k!='Current':
    def gain(id):
     b,=[x for x in tab21('bd_summary')if x['label']==lab[id] and x['scope']==('LB7'if cfg=='LB'else 'RAC')and x['ref']=='Current']
     return -float(b['bd_611_pct'])
    base,=[s for s in summary if s['cfg']==cfg and s['label']=='567']
    ratio=gain(k)/gain('567');limit=100+ratio*(base['time']-100)
    assert r['time']>100
    eff.append(dict(cfg=cfg,label=k,curve=lab[k],gain=gain(k),rom=freq[k],time=r['time'],unitTime=100*(limit-100)/(r['time']-100),unitStorage=100*ratio*freq['567']/freq[k],timeLimit=limit,storageLimit=ratio*freq['567']))
 for key,d in [('times',summary),('point_times',out),('drop',sensitivity),('efficiency',eff)]:
  if save:save22(key,d)
  else:assert tab22(key)==[{k:str(x)for k,x in v.items()}for v in d]
if __name__=='__main__':analyze()
