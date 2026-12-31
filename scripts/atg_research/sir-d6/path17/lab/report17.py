from seventeen import *
targets={v:'Sum384'for v in ('Pair17','Lean17','One17')}
def run(write=True):
 def emit(k,rows):
  if write:save17(k,rows)
  else:assert tab17(k)==[{a:str(b)for a,b in v.items()}for v in rows],k
 rows=[];parts=[];historical=[]
 for part,field,dig,src in [('check','i','rowhash','bvi_bits'),('ctc','cid','order','ctc')]:
  data={(v[field],v['label']):v for v in tab17(src)}
  old={(v[field],v['label']):v for v in tab16(src)}
  rv={(v['i'],v['label']):v for v in tab16('verified_'+part)}
  hist={x['case']:x for x in read(d5/'tables/bv_points.csv')if x['model']=='D'}
  for i,a in by(tab17('verified_'+part),lambda v:v['i']).items():
   u=data[i,'Current'];den=int(u['bits']);info=dict(sample=part,cfg=u['cfg'],seq=u['seq'],qp=u['qp'],i=i);scale=100/den
   if part=='ctc':
    d=hist[u['case']];assert int(d['bits'])==den
    historical.append(dict(cfg=u['cfg'],seq=u['seq'],**{k:(float(u['nominal'])-float(data[i,k]['nominal']))*scale for k in ['567','A4','Sum512','Sum384','Lean17','Pair17','One17']},D4=(float(u['nominal'])-float(d['cost']))*scale))
   assert len(a)==3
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
 emit('capacity',report(historical,['567','A4','Sum512','Sum384','D4','Lean17','Pair17','One17'],[]))
 emit('channel',report(parts,['t'+str(i)for i in range(49)],['sample','label']))
def cost(write=True):
 def emit(tag,rows):
  if write:save17(tag,rows)
  else:assert tab17(tag)==[{k:str(v)for k,v in r.items()}for r in rows],tag
 parent={v['label']:v for v in tab16('catalog')}
 mem={v['label']:v for v in tab16('memory')}

 card={v['name']:v for v in tab17('cards')}
 obj={v['label']:v for v in tab17('cost_summary')if v['layout']=='packed'}
 sizes=[mem[x]for x in ('567','Sum384','Sum512')]
 out=[];trace=[]
 for k,z in by(tab17('ctc'),lambda v:v['label']).items():
  p=parent[targets.get(k,k)];r=z[0]
  out.append(dict(label=k,round='SIR-D6-17-R1',identity=r['identity'],model=card[k]['hash']if k in targets else p['model'],edge=p['edge'],selector=p['selector'],parent=p['model']if k in targets else '',reader=r['decoder'],mode='fixed decisions + native'if k in targets else'prior verified',records=len(z),frames=sum(int(y['checked'])for y in z),plan=sha(pub17/'frozen.json')))
  if k not in targets:continue
  b=mem['Sum384'].copy()
  m=int(card[k]['clocks']);mean_array=int(card[k]['mean']);control=int(card[k]['fixed'])
  state=47*(32*(m+2)+1)+32+4
  old=49*(128+1)+32
  drop=38*28+8+2724*(1-mean_array)+old-state
  trace.append(dict(label=k,clocks=m,rows=47,width=16,controller=control,prev_controller=1715,online=state,prev_online=old,bank=0,prev_bank=38*28+8,center=2724*mean_array,prev_center=2724,saved=drop,object=int(obj[k]['bytes'])))
  b.update(label=k,weights=int(b['weights'])-1715+control,cal=int(b['cal'])-49,other_history=int(b['other_history'])-drop,fixed=int(b['fixed'])-1715+control-49,object_extra=int(obj[k]['bytes']))
  assert b['fixed']==sum(int(b[t])for t in ['base','weights','cal','border','selector'])
  sizes.append(b)
 emit('catalog',out);emit('memory',sizes);emit('states',trace)
 curves={(r['label'],r['scope']):-float(r['bd_611_pct'])for r in tab17('bd_summary')if r['ref']=='Current'}
 time={(r['label'],r['cfg']):float(r['timepct'])-100 for r in tab17('time_summary')}
 weight={v['label']:int(v['fixed'])for v in sizes}
 out=[]
 for cfg,s in [('LB','LB7'),('RA','RAC')]:
  g0=curves['567',s];t0=time['567',cfg];b0=weight['567']
  for k in ['567','Sum384','Lean17','Pair17','One17']:
   g=curves[k,s];d=time[k,cfg];b=weight[k]
   out.append(dict(cfg=cfg,label=k,rate=-g,near=3-g,time=100+d,over=d,model=b,value_time=100*g*t0/(g0*d),value_fixed=100*g*b0/(g0*b),limit3_time=100+3*t0/g0,limit3_bytes=3*b0/g0,limit_time=100+g*t0/g0,limit_bytes=g*b0/g0))
 emit('value567',out)
 rr=[]
 for (k,c,b),z in by([u for u in tab17('bd')if u['label']in targets],lambda r:(r['label'],r['cfg'],r['ref'])).items():
  a=[float(u['bd_611_pct'])for u in z]
  vals=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  rr.append(dict(label=k,cfg=c,ref=b,n=len(z),avg=mean(a),lo=min(vals),hi=max(vals),win=sum(r<0 for r in a)))
 emit('stability',rr)

def sections():
 a=[]
 for k,f in [('Sum384',work16/'Read16Sum384')]+[(v,work17/('Read17'+v))for v in targets]:
  x=subprocess.check_output(['size','-A',str(f)]).decode()
  def val(p):return sum(int(line.split()[1])for line in x.splitlines()if line.startswith(p))
  a.append(dict(label=k,bytes=f.stat().st_size,text=val('.text'),rodata=val('.rodata'),sha=sha(f)))
 save17('sections',a)
if __name__=='__main__':
 run()
 if len(sys.argv)==1:cost();sections()
