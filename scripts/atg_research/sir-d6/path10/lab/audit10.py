from ten import *
from freeze10 import models as modes
def calc(write=True):
 def emit(tag,rows):
  if write:save10(tag,rows)
  else:assert tab10(tag)==[{k:str(v)for k,v in r.items()}for r in rows],tag
 catalogs={v['label']:v for v in tab9('catalog')};cat=[]
 for k,z in by(tab10('ctc'),lambda v:v['label']).items():
  a=catalogs[k if k not in modes else 'Flow8'];w=z[0]
  cat.append(dict(label=k,round='SIR-D6-10-R1',identity=w['identity'],model=sha(work10/(modes[k][0]+'.dat')) if k in modes else a['model'],edge=a['edge'],selector=a['selector'],reader=w['decoder'],mode='native fixed-decision' if k in modes else'prior verified',records=len(z),frames=sum(int(h['checked']) for h in z),plan=sha(pub10/'frozen.json')))
 emit('catalog',cat)
 sizes=[]
 for v in tab9('memory'):
  if v['label']in ['567','Flow4','Flow8']:sizes.append(v)
 for k,z in by(tab10('verified_check'),lambda r:r['label']).items():
  v=next(t for t in sizes if t['label']=='Flow8').copy()
  w=(work10/(modes[k][0]+'.dat')).stat().st_size
  v.update(label=k,weights=w,fixed=int(v['fixed'])-int(v['weights'])+w,selector_obj=2048*2+2*6+6+18,object_extra=z[0]['object'])
  assert int(z[0]['reference'])-int(z[0]['object'])==3008
  sizes.append(v)
 emit('memory',sizes)
 curve={(r['label'],r['scope']):-float(r['bd_611_pct']) for r in tab10('bd_summary') if r['ref']=='Current'}
 time={(r['label'],r['cfg']):float(r['timepct'])-100 for r in tab10('time_summary')}
 weight={v['label']:int(v['fixed'])for v in sizes}
 out=[]
 for cfg,s in [('LB','LB7'),('RA','RAC')]:
  g0=curve['567',s];t0=time['567',cfg];b0=weight['567']
  for k in ['567','Flow8','Scale4','Scale8']:
   g=curve[k,s];d=time[k,cfg];b=weight[k]
   out.append(dict(cfg=cfg,label=k,rate=-g,near=3-g,time=100+d,over=d,model=b,value_time=100*(g*t0)/(g0*d),value_fixed=100*(g*b0)/(g0*b),limit3_time=100+3*t0/g0,limit3_bytes=3*b0/g0))
 emit('value567',out)
 s=[]
 for (k,c,b),z in by([u for u in tab10('bd')if u['label']in modes],lambda r:(r['label'],r['cfg'],r['ref'])).items():
  a=[float(u['bd_611_pct'])for u in z]
  vals=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  s.append(dict(label=k,cfg=c,ref=b,n=len(z),avg=mean(a),lo=min(vals),hi=max(vals),win=sum(r<0 for r in a)))
 emit('stability',s)
if __name__=='__main__':calc()
