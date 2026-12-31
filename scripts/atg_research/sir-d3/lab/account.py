from analysis import *
packed=root/'packed';packed.mkdir(exist_ok=True)
metrics=['tests','variables','wired','original','reads','linear','small','add','xor','pop','shift','calc','multiply','variable_shift','serial','act','formula']
def metrics0():
 alls=[];handlers=[];g0={};summary=[];maskcounts=co.Counter()
 for r in get('counts'):
  if r['set']!='v':continue
  src=cases[int(r['case_id'])]
  if src['window']not in ('main','extra'):continue
  gi=int(r['group']);p0=int(r['task']);mask=int(r['pattern'])
  if gi in core:maskcounts[src['cfg'],gi,p0,mask]+=int(r['count'])
 plans0=[w for w in plans+follow+analytic if w not in controls]
 totals=co.Counter()
 for r in get('baseline'):
  c=points[r['case']]
  if c['window']in ('main','extra'):totals[c['cfg']]+=int(r['n'])
 for name in plans0:
  prefix=name.split('-')[0]if name in analytic else name
  rs,items,blocks=resources(prefix,False)
  if name in analytic:
   for r in rs:
    r['model']=name
    if r['group']==4:
     r['size']+=4;r['correction_bits']+=32;r['payload']+=4
   base=flat_prog([r for r in pointer(models/(prefix+'.json')) if r['g']==4],4)
   testbit=base[3].index(qual(term(4,21)))
   variant=['lift','skip','both','flat'].index(name.split('-')[-1])
   blocks.append(bytes([testbit,64,128,variant]))
  file=packed/(name+'.s3');file.write_bytes(b''.join(blocks))
  for row in items:
   row.update(model=name,formula=int(name in analytic and row['group']==4))
  handlers+=items;alls+=rs
  for part,gg in parts.items():
   y=[q for q in items if q['group']in gg];h=[q for q in rs if q['group']in gg];am=sum(q['size']for q in h)
   if part=='pair':assert file.stat().st_size==am
   b0=dict(model=name,part=part,**{k:sum(x[k]for x in h)for k in ['raw','branches','linear','plain','parity','pop','questions','size','payload','correction_bits','transform_bits','response_bits','slopes_bits']},sha=sha(file))
   b0['drop']=100*(1-am/(g0[part]['size']if name!=old else am));b0['payload_drop']=100*(1-b0['payload']/(g0[part]['payload']if name!=old else b0['payload']))
   b0.update({k+'_max':max(x[k]for x in y)for k in ['tests','reads','xor','pop','add','limit']})
   if name==old:g0[part]=b0
   summary.append(b0)
   for c in ['LB','RA']:
    wc=[maskcounts[c,x['group'],x['role'],x['pattern']]for x in y];n=sum(wc)
    mm={k:sum(v*x[k]for x,v in zip(y,wc))/n for k in metrics}
    b=dict(model=name,part=part,cfg=c,regular=totals[c],n=n,share=100*n/totals[c],**mm)
    # A packed old response is one logical read. Each active calibration uses one small coefficient pair.
    b['with_control']=mm['reads']+mm['calc']
    b['test_drop']=100*(1-b['tests']/(g0[part,c]['tests']if name!=old else b['tests']))
    b['read_drop']=100*(1-b['reads']/b['original']);b['after_drop']=100*(1-b['with_control']/b['original'])
    b['local_saved_per_bin']=(b['original']-b['with_control'])*n/totals[c]
    if name==old:g0[part,c]=b
    metrics0.cost.append(b)
 save('sizes',summary);save('gates',handlers);save('cost',metrics0.cost);save('segments',alls)
def reference():
 z=idx(get('gains'),'model','part','cfg','sample')
 d=idx(get('sizes'),'model','part')
 u=idx(get('cost'),'model','part','cfg')
 tab=[]
 for n in allnames:
  for c in ['LB','RA']:
   for p in parts:
    a=z[n,p,c,'both'];row=dict(model=n,stage=stage(n),part=p,cfg=c,old=a['parent'],saving=a['saved'],change=a['increment'],ret=a['ret'],total=a['overall'],total_ref=a['all567'],win=a['better'],main=z[n,p,c,'main']['increment'],extra=z[n,p,c,'extra']['increment'])
    for k in ['size','drop','payload','branches','linear','questions','limit_max','add_max','reads_max']:row[k]=d.get((n,p),{}).get(k,'')
    for k in ['tests','reads','add','xor','pop','test_drop','read_drop','after_drop','with_control','calc','multiply','variable_shift','serial','formula']:row[k]=u.get((n,p,c),{}).get(k,'')
    tab.append(row)
    if p=='pair'and n in hl and (n,p)in d and (c=='LB'or n in ['F2_6-safe','P1_6-auto','tI_F8','F1_6-auto']):
     print(n,c,row['size'],row['payload'],row['branches'],*[round(float(row[k]),2)for k in ['drop','tests','reads','calc','add','xor','pop','test_drop','read_drop','after_drop']])
 save('scorecard',tab)
if __name__=='__main__':
 freeze();metrics0.cost=[];metrics0();reference()

