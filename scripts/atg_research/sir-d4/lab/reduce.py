from metrics import *
ns=[f'N{j:02}'for j in range(1,10)]
main=['B8','H16','L4','D8','S4']
alias={'OneScale':'D8','Sparse':'S4'}
def panel_scope(x):
 return [x['split'],'pooled',x['window'],*x['pools'].split()]
def evaluate():
 R=get('develop')+get('audit');nb=len(R)
 look=idx(R,'cid','role','model');roster=sorted(set(v['model'] for v in R))
 assert nb==len(roster)*37*64
 obs=idx(get('history'),'case','task')
 cost=idx(get('reference'),'case')
 archived=idx(get('d1'),'case')
 y0=[];parts=[];points=[];per_task=[];per_group=[];scopes=[];seq=[];qps=[];titles=[];counter=[];mats=[]
 for mm in roster:
  m=alias.get(mm,mm);views=co.defaultdict(list);pr=co.defaultdict(list);combined=co.defaultdict(list)
  for x in panel:
   cid=x['cid'];key=x['case'];den=int(x['ref_bits']);rate567=int(cost[key,]['bits'])
   assert (cost[key,]['source'],cost[key,]['ref_bits'])==(x['source'],x['ref_bits'])
   v=co.Counter()
   for rid,id0 in enumerate(targets):
    r=look[cid,str(rid),mm];b=obs[key,str(rid)]
    assert int(b['n'])==int(r['n'])and abs(float(b['parent_cost'])-float(r['old']))<1e-6 and abs(float(b['raw_cost'])-float(r['raw']))<1e-6
    if mm=='Base':assert r['old']==r['cost']
    for k in ['old','cost','raw','n','kl','changed','reads','clipped']:v[k]+=float(r[k])
    gain=100*(float(r['old'])-float(r['cost']))/den
    v[id0['unit']]+=gain;v[id0['key']]=gain
    if m in main:
     for scope in [x['split'],'pooled']:
      pr[scope,x['cfg'],rid].append((gain,int(r['n']),float(r['old']),float(r['cost']),int(r['reads']),100*(float(r['raw'])-float(r['old']))/den))
    if m=='B8':parts.append(dict(case=key,cid=cid,cfg=x['cfg'],split=x['split'],role=id0['key'],task=id0['label'],n=r['n'],old=r['old'],cost=r['cost'],gain=gain,kl=100*float(r['kl'])/den))
   assert int(v['n'])==int(x['n'])
   delta=v['old']-v['cost'];first=100*(v['raw']-v['old'])/den;gain=100*delta/den
   assert abs(first-float(archived[key,]['baseline567']))<1e-7
   assert abs(gain-sum(v[k]for k in ns))<1e-6
   tri=v['N09.5']+v['N04']+v['N05']
   p0=dict(model=m,cid=cid,case=key,cfg=x['cfg'],split=x['split'],seq=x['seq'],start=x['start'],qp=x['qp'],frames=x['frames'],ref_bits=den,host_bits=rate567,regular=int(v['n']),reference=v['old'],after=v['cost'],bits_saved=delta,base=first,gain=gain,host_share=delta*100/rate567,total=first+gain,triangle=tri,rest=gain-tri,uncovered=v['N09.5'],active=gain-v['N09.5'],kl=100*v['kl']/den,reads=v['reads']/v['n'],different=100*v['changed']/v['n'],clipped=int(v['clipped']),**{k:v[k] for k in ns})
   points.append(p0)
   for name in panel_scope(x):views[name,x['cfg']].append(p0)
  def summarize(S):
   d=dict(n=len(S),sequences=len(set(q['seq']for q in S)))
   for k in ['base','gain','host_share','total','triangle','rest','uncovered','active','kl','different',*ns]:d[k]=mean(float(p[k])for p in S)
   d['wins']=sum(p['gain']>1.e-9 for p in S)
   d['over20']=sum(p['gain']>=.20 for p in S)
   d['min']=min(p['gain']for p in S);d['max']=max(p['gain']for p in S)
   d['regular']=sum(p['regular']for p in S)
   d['avg_reads']=sum(p['reads']*p['regular']for p in S)/d['regular']
   d['var']=sum(p['clipped'] for p in S)
   d['by_title']=mean(mean(p['gain'] for p in a)for a in by(S,lambda v:v['seq']).values())
   return d
  for (scope,c),values in views.items():
   ds=summarize(values);scopes.append(dict(model=m,scope=scope,cfg=c,**ds))
   if scope in ['audit','build','pooled','LB7','RAC']:
    bys=by(values,lambda p:p['seq'])
    for title,segment in bys.items():
     titles.append(dict(model=m,scope=scope,cfg=c,seq=title,**summarize(segment)))
    for k,vv in by(values,lambda x:int(x['qp'])).items():qps.append(dict(model=m,scope=scope,cfg=c,qp=k,**summarize(vv)))
   if scope=='pooled':
    for k,vv in by(values,lambda x:(x['split'],x['seq'],int(x['start']))).items():
     assert sorted(int(p['qp'])for p in vv)==[22,27,32,37]
     seq.append(dict(model=m,cfg=c,split=k[0],seq=k[1],start=k[2],**summarize(vv)))
  for (scope,c,rid),s in pr.items():
   g,n,o,t,reads,base=map(list,zip(*s));id0=targets[rid]
   per_task.append(dict(model=m,scope=scope,cfg=c,part=id0['unit'],role=id0['key'],task=id0['label'],n=sum(n),old=sum(o),new=sum(t),gain=mean(g),old_gain=mean(base),micro=100*(1-sum(t)/sum(o))if sum(o)else'',reads=sum(reads)/sum(n)if sum(n)else 0,wins=sum(t0>1e-9 for t0 in g),points=len(g)))
 for k,r in by(per_task,lambda x:(x['model'],x['scope'],x['cfg'],x['part'])).items():
  sn=sum(v['n']for v in r);o=sum(v['old']for v in r);nw=sum(v['new']for v in r)
  per_group.append(dict(model=k[0],scope=k[1],cfg=k[2],part=k[3],n=sn,increment=sum(v['gain']for v in r),base=sum(v['old_gain']for v in r),after=sum(v['gain']+v['old_gain']for v in r),micro=100*(1-nw/o)if o else 0,reads=sum(v['reads']*v['n']for v in r)/sn))
 point=idx(points,'cid','model')
 matched=[]
 for cid,x in enumerate(panel):
  f=lambda n:point[str(cid),n]
  x1=f('CrossSame');x0=f('OwnSame');assert x1['reads']==x0['reads']
  assert all(look[str(cid),str(j),'CrossSame']['reads']==look[str(cid),str(j),'OwnSame']['reads']for j in range(37))
  matched.append(dict(case=x['case'],split=x['split'],cfg=x['cfg'],reads=x0['reads'],within=x0['gain'],cross=x1['gain'],net=x1['gain']-x0['gain'],adapt=f('StateAll')['gain']-f('StateSelf')['gain'],residual=f('B8')['gain']-f('NoNamed')['gain'],state=f('B8')['gain']-f('NoPublicState')['gain'],labels=f('B8')['gain']-f('NoPublicTable')['gain'],joint_fit=f('B8')['gain']-f('Prior')['gain'],interaction=f('B8')['gain']-f('Static')['gain']-f('State')['gain'],delay=f('NoLag1')['gain']-f('B8')['gain']))
 for (split,cfg),v in by(matched,lambda x:(x['split'],x['cfg'])).items():
  counter.append(dict(split=split,cfg=cfg,**{k:mean(r[k]for r in v)for k in list(matched[0])[3:]},better=sum(r['net']>0 for r in v),n=len(v)))
 wires=get('develop_wire')+get('audit_wire')
 agg=co.defaultdict(co.Counter)
 for w in wires:
  z=panel[int(w['cid'])];i=int(w['source']);out=targets[int(w['destination'])]['unit']
  for subset in [z['split'],'pooled']:
   m=agg[subset,z['cfg'],ns[i],out]
   m['gain']+=100*float(w['gain'])/float(z['ref_bits'])
   for k in ['static_nonzero','dynamic_nonzero','moved','n']:m[k]+=int(w[k])
 for (subset,c,em,rec),s in sorted(agg.items()):
  count=sum(r['cfg']==c and subset in panel_scope(r)for r in panel)
  mats.append(dict(split=subset,cfg=c,source=em,reader=rec,drop=s['gain']/count,cases=count,events=s['n'],named_static=s['static_nonzero'],named_dynamic=s['dynamic_nonzero'],changed=s['moved']))
 blocks=co.defaultdict(co.Counter)
 for r in get('develop_block')+get('audit_block'):
  i=int(r['cid']);x=panel[i];sube='first'if int(r['epoch'])==0 else'later'
  for group in [x['split'],'pooled']:
   z=blocks[group,x['cfg'],sube];z['n']+=int(r['events'])
   for k in ['increment','reduced','high']:z[k]+=100*float(r[k])/float(x['ref_bits'])
 fr=[]
 for (group,c,s),z in sorted(blocks.items()):
  cnt=sum(q['cfg']==c and group in panel_scope(q)for q in panel)
  fr.append(dict(split=group,cfg=c,when=s,n=z['n'],**{k:z[k]/cnt for k in ['increment','reduced','high']}))
 for name,arr in [('overall',scopes),('points',points),('by_title',titles),('by_window',seq),('qp',qps),('nine',per_group),('all_tasks',per_task),('parts',parts),('matched',matched),('contrast',counter),('edges',mats),('epochs',fr)]:save(name,arr)
 for s in ['build','audit','pooled','LB7','RAC']:
  for x in scopes:
   if x['model']=='B8' and x['scope']==s:print(s,x['cfg'],*[round(x[k],6) for k in ['n','base','gain','host_share','total','wins','min','max','over20']])
 print('edge')
 for c in ['LB','RA']:
  print(c,[(v['source'],v['reader'],round(v['drop'],5))for v in sorted([v for v in mats if v['split']=='audit'and v['cfg']==c],key=lambda x:-x['drop'])[:7]])
if __name__=='__main__':evaluate()
