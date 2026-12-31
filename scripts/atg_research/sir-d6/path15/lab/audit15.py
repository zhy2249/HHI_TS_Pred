from fifteen import *
modes=("Arc384","Arc512")
def calc(write=True):
 def emit(tag,rows):
  if write:save15(tag,rows)
  else:assert tab15(tag)==[{k:str(v)for k,v in r.items()}for r in rows],tag

 layout={z['label']:z for z in tab15('layout')}
 base={z['label']:z for z in tab13('catalog')}
 sizes=[v for v in tab13('memory')if v['label']in ('567','PrismS','PrismH')]
 out=[]
 for k,z in by(tab15('ctc'),lambda v:v['label']).items():
  a=base[k if k not in modes else 'PrismS'];w=z[0]
  out.append(dict(label=k,round='SIR-D6-15-R1',identity=w['identity'],model=layout[k]['digest'] if k in modes else a['model'],edge=a['edge'],selector=a['selector'],parent=sha(pub13/'frozen.json') if k in modes else '',reader=w['decoder'],mode='integrated integer replay + native'if k in modes else'prior verified',records=len(z),frames=sum(int(h['checked']) for h in z),plan=sha(pub15/'frozen.json')))
  if k in modes:
   t=layout[k];v=next(h for h in sizes if h['label']=='PrismS').copy()
   v.update(label=k,weights=int(t['net'])+1715+108,cal=321,fixed=int(t['fixed']),other_history=int(v['other_history'])+4,object_extra=next(q['object']for q in tab15('verified_check')if q['label']==k))
   assert sum(int(v[q])for q in ['base','weights','cal','border','selector'])==int(v['fixed'])
   sizes.append(v)
 emit('memory',sizes);emit('catalog',out)
 curve={(r['label'],r['scope']):-float(r['bd_611_pct'])for r in tab15('bd_summary')if r['ref']=='Current'}
 time={(r['label'],r['cfg']):float(r['timepct'])-100 for r in tab15('time_summary')}
 weight={v['label']:int(v['fixed'])for v in sizes}
 out=[]
 for cfg,s in [('LB','LB7'),('RA','RAC')]:
  g0=curve['567',s];t0=time['567',cfg];b0=weight['567']
  for k in ['567','PrismS','Arc384','Arc512']:
   g=curve[k,s];d=time[k,cfg];b=weight[k]
   out.append(dict(cfg=cfg,label=k,rate=-g,near=3-g,time=100+d,over=d,model=b,value_time=100*(g*t0)/(g0*d),value_fixed=100*(g*b0)/(g0*b),limit3_time=100+3*t0/g0,limit3_bytes=3*b0/g0,limit_time=100+g*t0/g0,limit_bytes=g*b0/g0))
 emit('value567',out)
 s=[]
 for (k,c,b),z in by([u for u in tab15('bd')if u['label']in modes],lambda r:(r['label'],r['cfg'],r['ref'])).items():
  a=[float(u['bd_611_pct'])for u in z]
  vals=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  s.append(dict(label=k,cfg=c,ref=b,n=len(z),avg=mean(a),lo=min(vals),hi=max(vals),win=sum(r<0 for r in a)))
 emit('stability',s)
def sections():
 rows=[]
 for version,target,files in [('13',work13,['Read13','obj/core.o']),('15',work15,['Read15','obj/core.o'])]:
  for k in files:
   f=target/k;out=subprocess.check_output(['size','-A',str(f)]).decode()
   def agg(prefix):return sum(int(s.split()[1])for s in out.splitlines()if s.startswith(prefix))
   rows.append(dict(version=version,file=k,bytes=f.stat().st_size,text=agg('.text'),rodata=agg('.rodata'),sha256=sha(f)))
 save15('sections',rows)
if __name__=='__main__':calc();sections()
