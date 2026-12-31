from eighteen import *
targets={v:'Pair17'for v in ('Wave18','Byte18','Swift18')}
def run(write=True):
 def emit(k,rows):
  if write:save18(k,rows)
  else:assert tab18(k)==[{a:str(b)for a,b in v.items()}for v in rows],k
 rows=[];parts=[];historical=[]
 for part,field,dig,src in [('check','i','rowhash','bvi_bits'),('ctc','cid','order','ctc')]:
  data={(v[field],v['label']):v for v in tab18(src)}
  old={(v[field],v['label']):v for v in tab17(src)}
  rv={(v['i'],v['label']):v for v in tab17('verified_'+part)}
  hist={x['case']:x for x in read(d5/'tables/bv_points.csv')if x['model']=='D'}
  for i,a in by(tab18('verified_'+part),lambda v:v['i']).items():
   u=data[i,'Current'];den=int(u['bits']);info=dict(sample=part,cfg=u['cfg'],seq=u['seq'],qp=u['qp'],i=i);scale=100/den
   if part=='ctc':
    d=hist[u['case']];assert int(d['bits'])==den
    historical.append(dict(cfg=u['cfg'],seq=u['seq'],**{k:(float(u['nominal'])-float(data[i,k]['nominal']))*scale for k in ['567','A4','Sum512','Pair17','Byte18','Wave18','Swift18']},D4=(float(u['nominal'])-float(d['cost']))*scale))
   assert len(a)==3
   for v in a:
    name=v['label'];h=targets[name]
    f=rv[i,h];ref=old[i,h];r=data[i,name]
    assert v['n']==r['events']and v['digest']==r[dig]and f['digest']==ref[dig]
    assert abs(float(v['cost'])-float(r['nominal']))<.0001 and abs(float(f['cost'])-float(ref['nominal']))<.0001
    assert all(v[k]==f[k]for k in ('n','active','paths','frames'))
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
 emit('capacity',report(historical,['567','A4','Sum512','Pair17','D4','Byte18','Wave18','Swift18'],[]))
 emit('channel',report(parts,['t'+str(i)for i in range(49)],['sample','label']))
def cost(write=True):
 def emit(tag,rows):
  if write:save18(tag,rows)
  else:assert tab18(tag)==[{k:str(v)for k,v in r.items()}for r in rows],tag
 parent={v['label']:v for v in tab17('catalog')}
 mem={v['label']:v for v in tab17('memory')}

 card={v['name']:v for v in tab18('cards')}
 obj={v['label']:v for v in tab18('verified_select')}
 sizes=[mem[x]for x in ('567','Pair17','Sum512')]
 out=[];trace=[]
 for k,z in by(tab18('ctc'),lambda v:v['label']).items():
  p=parent[targets.get(k,k)];r=z[0]
  out.append(dict(label=k,round='SIR-D6-18-R1',identity=r['identity'],model=card[k]['hash']if k in targets else p['model'],edge=p['edge'],selector=p['selector'],parent=p['model']if k in targets else '',reader=r['decoder'],mode='fixed decisions + native'if k in targets else'prior verified',records=len(z),frames=sum(int(y['checked'])for y in z),plan=sha(pub18/'frozen.json')))
  if k not in targets:continue
  b=mem['Pair17'].copy()
  q=card[k];n=int(q['nbytes'])
  state=6099;control=int(q['gate']);mean_array=int(q['center'])
  drop=2724*(1-mean_array)
  assert int(q['fixed'])==14306+n+control+108+272+637+796
  assert q['hash']==sha(work18/(k+'.bin'))
  trace.append(dict(label=k,clocks=2,rows=47,width=16,cycle=4 if k=='Wave18'else 8,controller=control,prev_controller=1692,online=state,prev_online=state,bank=0,prev_bank=0,center=2724*mean_array,prev_center=2724,saved=drop,object=int(obj[k]['object'])))
  b.update(label=k,weights=n+control+108,other_history=int(b['other_history'])-drop,fixed=int(q['fixed']),object_extra=int(obj[k]['object']))
  assert b['fixed']==sum(int(b[t])for t in ['base','weights','cal','border','selector'])
  sizes.append(b)
 emit('catalog',out);emit('memory',sizes);emit('states',trace)
 curves={(r['label'],r['scope']):-float(r['bd_611_pct'])for r in tab18('bd_summary')if r['ref']=='Current'}
 time={(r['label'],r['cfg']):float(r['timepct'])-100 for r in tab18('time_summary')}
 weight={v['label']:int(v['fixed'])for v in sizes}
 out=[]
 for cfg,s in [('LB','LB7'),('RA','RAC')]:
  g0=curves['567',s];t0=time['567',cfg];b0=weight['567']
  for k in ['567','Pair17','Byte18','Wave18','Swift18']:
   g=curves[k,s];d=time[k,cfg];b=weight[k]
   out.append(dict(cfg=cfg,label=k,rate=-g,near=3-g,time=100+d,over=d,model=b,value_time=100*g*t0/(g0*d),value_fixed=100*g*b0/(g0*b),limit3_time=100+3*t0/g0,limit3_bytes=3*b0/g0,limit_time=100+g*t0/g0,limit_bytes=g*b0/g0))
 emit('value567',out)
 rr=[]
 for (k,c,b),z in by([u for u in tab18('bd')if u['label']in targets],lambda r:(r['label'],r['cfg'],r['ref'])).items():
  a=[float(u['bd_611_pct'])for u in z]
  vals=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  rr.append(dict(label=k,cfg=c,ref=b,n=len(z),avg=mean(a),lo=min(vals),hi=max(vals),win=sum(r<0 for r in a)))
 emit('stability',rr)

def sections():
 a=[]
 for k,f in [('Pair17',work17/'Read17Pair17')]+[(v,work18/('Read18'+v))for v in targets]:
  x=subprocess.check_output(['size','-A',str(f)]).decode()
  def val(p):return sum(int(line.split()[1])for line in x.splitlines()if line.startswith(p))
  a.append(dict(label=k,bytes=f.stat().st_size,text=val('.text'),rodata=val('.rodata'),sha=sha(f)))
 save18('sections',a)
if __name__=='__main__':
 run()
 if len(sys.argv)==1:cost();sections()
