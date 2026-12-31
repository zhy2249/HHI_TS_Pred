from analysis import *
def calc():
 # The other 234 response slots carry their original values. Use identical descriptor budgets.
 ids={(int(v['group']),int(v['local'])):int(v['original']) for v in get('dictionary')}
 cod0=next(k for k,s in SP.items()if s['kind']==0 and s['levels']==64)
 rr=co.defaultdict(list);wm=0
 for (g,j),(b,m,v)in T.items():
  step0=functools.reduce(math.gcd,[k-min(v)for k in v])or 1;assert step0==1<<lg(step0)
  bit=8 if ids[g,j]>=292 else 4;wm+=bit*8
  off=min(v)+(1<<(bit-1))*step0
  c=rules(g,j,cod0,off,lg(step0),bit,[(q-off)//step0 for q in v])
  assert np.array_equal(direct(c),v)
  rr[g].append(c)
 assert wm==13312
 cases0=idx(get('cases'),'case');ev=co.Counter();den=co.Counter();quer=co.Counter()
 for row in get('baseline'):
  v=cases0[row['case'],]
  if v['window']in ['main','extra']:
   den[v['cfg']]+=int(row['n']);quer[v['cfg']]+=int(row['queries'])
 for row in get('counts'):
  if row['set']=='v':
   v=cases[int(row['case_id'])]
   if v['window']in ['main','extra']:ev[int(row['group']),int(row['task']),int(row['pattern']),v['cfg']]+=int(row['count'])
 cost_all=co.Counter();memory=0
 additional=0;checks0=co.Counter()
 for g in rr:
  prog=flat_prog(rr[g],g)
  blob=pack(prog,[]);assert recover(g,blob.data,False)[0]==prog;memory+=len(blob.data)
  if g not in core:additional+=len(blob.data)
  for e in countops(prog):
   for cfg in ('LB','RA'):
    freq=ev[g,e['role'],e['pattern'],cfg];cost_all[cfg]+=freq*e['reads'];checks0[cfg]+=freq*e['tests']
 assert quer==cost_all
 budget=idx(get('sizes'),'model','part')
 assert memory==additional+int(budget[old,'pair']['size'])
 out=[]
 for s in get('cost'):
  if s['part']!='pair':continue
  k,c=s['model'],s['cfg'];w=budget[k,'pair']
  base=memory+388;packed=additional+int(w['size'])+388
  d=dict(model=k,cfg=c,all_terms=234+int(w['branches']),all_bytes=packed,ref_bytes=base,all_drop=100*(1-packed/base),all_response=wm-4864+float(w['payload']),ref_response=wm,
         old_reads=quer[c]/den[c],new_reads=quer[c]/den[c]-float(s['local_saved_per_bin']),old_tests=checks0[c]/den[c],new_tests=checks0[c]/den[c]+(float(s['tests'])-float(s['tests'])/(1-float(s['test_drop'])/100))*float(s['n'])/den[c],share=s['share'])
  for k0 in ['reads','tests']:d['drop_'+k0]=100*(1-d['new_'+k0]/d['old_'+k0])
  out.append(d)
 save('whole',out)
def compare():
 # Same task denominators for previous D2 and new D3.
 d2=idx(get('archive_ops'),'plan','sample','cfg','id')
 gm=idx(get('gains'),'model','part','cfg','sample')
 rp=[]
 for k in [old,'cX14','cY11','rH25_18']:
  for c in ['LB','RA']:
   vals=[d2[k,'both',c,g]for g in ['N07','N02']];n=sum(int(x['active'])for x in vals)
   v=dict(model=k,cfg=c,query=sum(int(x['query'])for x in vals),events=n)
   for key in ['checks','reads','slopes','xor','acc']:v[key]=sum(float(x[key])*int(x['regular'])for x in vals)/n
   v['retained']=gm[k,'pair',c,'both']['ret']
   rp.append(v)
 for k in get('cost'):
  if k['model']in keep+['F2_6-safe','P1_6-auto','F1_6-auto','F2_6-auto','F2_6-bit','F2_6-skip']and k['model']!=old and k['part']=='pair':
   q=next(x for x in get('sizes')if x['model']==k['model'] and x['part']=='pair')
   rp.append(dict(model=k['model'],cfg=k['cfg'],query=q['branches'],events=k['n'],checks=k['tests'],reads=k['with_control'],slopes=k['linear'],xor=k['xor'],acc=k['add'],retained=gm[k['model'],'pair',k['cfg'],'both']['ret']))
 for x in rp:
  if x['model']==old:
   c=next(y for y in get('cost')if y['model']==old and y['part']=='pair'and y['cfg']==x['cfg'])
   assert abs(x['checks']-float(c['tests']))<1e-7 and abs(x['reads']-float(c['reads']))<1e-7
 save('previous',rp)
if __name__=='__main__':calc();compare()

