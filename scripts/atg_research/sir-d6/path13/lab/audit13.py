from thirteen import *
from seal13 import models as modes
def calc(write=True):
 def emit(tag,rows):
  if write:save13(tag,rows)
  else:assert tab13(tag)==[{k:str(v)for k,v in r.items()}for r in rows],tag
 catalogs={v['label']:v for v in tab12('catalog')};cat=[]
 for k,z in by(tab13('ctc'),lambda v:v['label']).items():
  a=catalogs[k if k not in modes else 'Axis8'];w=z[0]
  cat.append(dict(label=k,round='SIR-D6-13-R1',identity=w['identity'],model=sha(work13/f'atom{modes[k][0]}.dat')if k in modes else a['model'],edge=a['edge'],selector=a['selector'],parent=sha(pub12/'frozen.json')if k in modes else '',reader=w['decoder'],mode='native fixed-decision' if k in modes else'prior verified',records=len(z),frames=sum(int(h['checked']) for h in z),plan=sha(pub13/'frozen.json')))
 emit('catalog',cat)
 sizes=[]
 for v in tab12('memory'):
  if v['label']in ['567','Axis8','Axis4']:sizes.append(v)
 for k in ['PrismS','PrismH']:
  n=modes[k][0]
  t=next(r for r in tab13('bound_summary')if int(r['id'])==n)
  v=next(t for t in sizes if t['label']=='Axis8').copy()
  static=(work13/f'atom{n}.dat').stat().st_size
  assert static+512==int(t['fixed'])
  v.update(label=k,weights=int(v['weights'])+static,cal=int(v['cal'])+512,fixed=int(v['fixed'])+static+512,other_history=int(v['other_history'])+int(t['extra']),object_extra=next(z['object']for z in tab13('sites_check')if z['label']==k))
  sizes.append(v)
 emit('memory',sizes)
 curve={(r['label'],r['scope']):-float(r['bd_611_pct'])for r in tab13('bd_summary')if r['ref']=='Current'}
 time={(r['label'],r['cfg']):float(r['timepct'])-100 for r in tab13('time_summary')}
 weight={v['label']:int(v['fixed'])for v in sizes}
 out=[]
 for cfg,s in [('LB','LB7'),('RA','RAC')]:
  g0=curve['567',s];t0=time['567',cfg];b0=weight['567']
  for k in ['567','Axis8','PrismS','PrismH']:
   g=curve[k,s];d=time[k,cfg];b=weight[k]
   out.append(dict(cfg=cfg,label=k,rate=-g,near=3-g,time=100+d,over=d,model=b,value_time=100*(g*t0)/(g0*d),value_fixed=100*(g*b0)/(g0*b),limit3_time=100+3*t0/g0,limit3_bytes=3*b0/g0,limit_time=100+g*t0/g0,limit_bytes=g*b0/g0))
 emit('value567',out)
 s=[]
 for (k,c,b),z in by([u for u in tab13('bd')if u['label']in modes],lambda r:(r['label'],r['cfg'],r['ref'])).items():
  a=[float(u['bd_611_pct'])for u in z]
  vals=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  s.append(dict(label=k,cfg=c,ref=b,n=len(z),avg=mean(a),lo=min(vals),hi=max(vals),win=sum(r<0 for r in a)))
 emit('stability',s)
def sections():
 rows=[]
 for version,target,files in [('12',work12,['Read12','obj/core.o']),('13',work13,['Read13','obj/core.o'])]:
  for k in files:
   f=target/k;out=subprocess.check_output(['size','-A',str(f)]).decode()
   def agg(prefix):return sum(int(s.split()[1])for s in out.splitlines()if s.startswith(prefix))
   rows.append(dict(version=version,file=k,bytes=f.stat().st_size,text=agg('.text'),rodata=agg('.rodata'),sha256=sha(f)))
 save13('sections',rows)
if __name__=='__main__':calc();sections()
