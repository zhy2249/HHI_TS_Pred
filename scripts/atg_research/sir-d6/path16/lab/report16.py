from sixteen import *
targets={'Sum384':'Arc384','Sum512':'Arc512'}
def run(write=True):
 def emit(k,rows):
  if write:save16(k,rows)
  else:assert tab16(k)==[{a:str(b)for a,b in v.items()}for v in rows],k
 rows=[];parts=[];historical=[]
 for part,field,dig,src in [('check','i','rowhash','bvi_bits'),('ctc','cid','order','ctc')]:
  data={(v[field],v['label']):v for v in tab16(src)}
  old={(v[field],v['label']):v for v in tab15(src)}
  rv={(v['i'],v['label']):v for v in tab15('verified_'+part)}
  hist={x['case']:x for x in read(d5/'tables/bv_points.csv')if x['model']=='D'}
  for i,a in by(tab16('verified_'+part),lambda v:v['i']).items():
   u=data[i,'Current'];den=int(u['bits']);info=dict(sample=part,cfg=u['cfg'],seq=u['seq'],qp=u['qp'],i=i);scale=100/den
   if part=='ctc':
    d=hist[u['case']];assert int(d['bits'])==den
    historical.append(dict(cfg=u['cfg'],seq=u['seq'],**{k:(float(u['nominal'])-float(data[i,k]['nominal']))*scale for k in ['567','A4','Arc384','Arc512','Sum384','Sum512']},D4=(float(u['nominal'])-float(d['cost']))*scale))
   assert len(a)==2
   for v in a:
    name=v['label'];h=targets[name]
    f=rv[i,h];ref=old[i,h];r=data[i,name]
    assert v['n']==r['events']and v['digest']==r[dig]and f['digest']==ref[dig]
    assert abs(float(v['cost'])-float(r['nominal']))<.0001 and abs(float(f['cost'])-float(ref['nominal']))<.0001
    assert all(v[k]==f[k]for k in ('n','active','paths','published','frames'))
    diff=lambda k:(int(ref[k])-int(r[k]))*scale
    val=lambda k:(float(f[k])-float(v[k]))*scale
    family=[val('t'+str(j))for j in range(49)]
    assert abs(sum(family)-val('cost'))<1e-6
    rows.append(dict(**info,label=name,ref=h,gain=val('cost'),first=val('first'),later=val('cost')-val('first'),ep=val('ep'),reg=val('cost')-val('ep'),payload=diff('payload'),file=diff('bits'),whole=100-scale*int(r['bits']),delta=int(ref['bits'])-int(r['bits'])))
    parts.append(dict(**info,label=name,**{'t'+str(k):x for k,x in enumerate(family)}))
 fields='gain first later ep reg payload file whole'.split()
 scores=report(rows,fields,['sample','label','ref'])
 for r in scores:
  a=[t for t in rows if all(r[j]==t[j]for j in ['sample','label','cfg'])]
  r.update(win=sum(x['delta']>0 for x in a),ties=sum(x['delta']==0 for x in a),worst=min(x['file']for x in a),best=max(x['file']for x in a))
  print(r['sample'],r['cfg'],r['label'],*[round(r[q],6)for q in ['gain','file','win','ties']])
 emit('fee_total',scores);emit('fee_points',rows)
 emit('fee_clips',report(rows,fields,['sample','label','ref','seq']));emit('fee_qp',report(rows,fields,['sample','label','ref','qp']))
 emit('capacity',report(historical,['567','A4','Arc384','Arc512','D4','Sum384','Sum512'],[]))
 emit('channel',report(parts,['t'+str(i)for i in range(49)],['sample','label']))
def cost(write=True):
 def emit(tag,rows):
  if write:save16(tag,rows)
  else:assert tab16(tag)==[{k:str(v)for k,v in r.items()}for r in rows],tag
 parent={v['label']:v for v in tab15('catalog')}
 mem={v['label']:v for v in tab15('memory')}
 card={v['label']:v for v in tab16('storage')}
 sizes=[mem[k]for k in ('567','Arc384','Arc512')];out=[]
 for k,z in by(tab16('ctc'),lambda v:v['label']).items():
  a=parent[targets.get(k,k)];w=z[0]
  out.append(dict(label=k,round='SIR-D6-16-R1',identity=w['identity'],model=card[k]['sha']if k in targets else a['model'],edge=a['edge'],selector=a['selector'],parent=a['model']if k in targets else '',reader=w['decoder'],mode='fixed decisions + native'if k in targets else'prior verified',records=len(z),frames=sum(int(y['checked'])for y in z),plan=sha(pub16/'frozen.json')))
  if k in targets:
   b=mem[targets[k]].copy();u=int(card[k]['total'])
   b.update(label=k,base=u,fixed=int(b['fixed'])-int(b['base'])+u,other_history=int(b['other_history'])+8,object_extra=next(v['object']for v in tab16('verified_check')if v['label']==k))
   assert int(b['fixed'])==sum(int(b[j])for j in ['base','weights','cal','border','selector'])
   sizes.append(b)
 emit('catalog',out);emit('memory',sizes)
 curves={(r['label'],r['scope']):-float(r['bd_611_pct'])for r in tab16('bd_summary')if r['ref']=='Current'}
 time={(r['label'],r['cfg']):float(r['timepct'])-100 for r in tab16('time_summary')}
 weight={v['label']:int(v['fixed'])for v in sizes}
 out=[]
 for cfg,s in [('LB','LB7'),('RA','RAC')]:
  g0=curves['567',s];t0=time['567',cfg];b0=weight['567']
  for k in ['567','Arc384','Arc512','Sum384','Sum512']:
   g=curves[k,s];d=time[k,cfg];b=weight[k]
   out.append(dict(cfg=cfg,label=k,rate=-g,near=3-g,time=100+d,over=d,model=b,value_time=100*g*t0/(g0*d),value_fixed=100*g*b0/(g0*b),limit3_time=100+3*t0/g0,limit3_bytes=3*b0/g0,limit_time=100+g*t0/g0,limit_bytes=g*b0/g0))
 emit('value567',out)
 rr=[]
 for (k,c,b),z in by([u for u in tab16('bd')if u['label']in targets],lambda r:(r['label'],r['cfg'],r['ref'])).items():
  a=[float(u['bd_611_pct'])for u in z]
  vals=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  rr.append(dict(label=k,cfg=c,ref=b,n=len(z),avg=mean(a),lo=min(vals),hi=max(vals),win=sum(r<0 for r in a)))
 emit('stability',rr)
def sections():
 a=[]
 for k,f in [('Arc',work15/'Read15'),('Sum384',work16/'Read16Sum384'),('Sum512',work16/'Read16Sum512')]:
  x=subprocess.check_output(['size','-A',str(f)]).decode()
  val=lambda prefix:sum(int(v.split()[1])for v in x.splitlines()if v.startswith(prefix))
  a.append(dict(label=k,bytes=f.stat().st_size,text=val('.text'),rodata=val('.rodata'),sha=sha(f)))
 save16('sections',a)
if __name__=='__main__':
 run()
 if len(sys.argv)==1:cost();sections()
