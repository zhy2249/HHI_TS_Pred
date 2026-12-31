from tally import *
release=root/'release'
back=R/'nl1/register.csv'
def index():
 old=rows(back);assert len(old)==685
 high=cc.Counter()
 for q in old:
  k,x=re.fullmatch(r'(N\d-[\u4e00-\u9fff])([0-9]+)',q['id']).groups(); high[k]=max(high[k],int(x))
 nums={};v=get('versions')
 for r in v:
  n=r['id']
  if r['role'] in ('整族','单开','去一','局部组合'):
   k='N'+r['task']+'-'+{'整族':'全','单开':'单','去一':'减','局部组合':'合'}[r['role']]
   high[k]+=1;nums[n]=k+f'{high[k]:02d}'
 assert len(nums)==174 and len(set(nums.values())|{q['id']for q in old})==859
 return old,nums
def consolidate():
 old,nums=index()
 v=get('versions');original=idx([q for q in arch('timing')if q['stage']=='R1'],'method','cfg')
 times=idx(get('time_clean')+([q for q in get('time1')if q['id']!='Current']if(tables/'time1.csv').exists()else[]),'id','cfg')
 cost=idx(get('cost'),'id','cfg')
 tx=idx(get('direct'),'trial','ref','cfg')
 hx=idx(get('hold_direct'),'trial','ref','cfg')if(tables/'hold_direct.csv').exists()else{}
 cat0=[];roster=[];extra=[];cx=[]
 for r in v:
  n=r['id'];q=info[r['name']];g,t=int(r['source']),int(r['task']);solo=n in nums
  task='N'+str(t)if solo else ''
  alias=nums.get(n,'FD2-'+n)
  parent=idstr(groupkey(g,t))if solo else ''
  mate='Current'
  if r['role']=='去一':
   mate=parent
  if r['role']=='六项去一':mate=idstr(groupkey(g,7))
  if '_drop'in r['name']:mate='X5'
  z=dict(number=alias,id=n,role=r['role'],parent=nums.get(parent,''),mode=r['mode'],sps=r['sps'],definition=r['detail'],layout=r['layout'],Q=r['route'][20])
  for c in cfgs:
   a=tx[n,'Current',c];b=hx.get((n,'Current',c),{});k=cost[n,c];s=times.get((n,c))
   timing='';cpu='';refcpu='';detailed={}
   if s:
    timing='FD2-3'if s['rounds']=='3'else 'FD2-2'
    cpu=s['ratio'];detailed=s
   if (r['name'],c)in original:
    u=original[r['name'],c];refcpu=u['ratio']
    if not timing:cpu=refcpu;timing='ER1-'+u['rounds'];detailed=u
   z.update({c+'_'+k0:r0 for k0,r0 in dict(bd=a['bd_611_pct'],wins=a['wins'],hold=b.get('bd_611_pct',''),hold_wins=b.get('wins',''),cpu=cpu,method=timing,refcpu=refcpu,hits=k['tables_used'],weights_B=k['weight_B'],loads=k['per_regular'],peak=k['peak']).items()})
   if timing:
    extra.append(dict(number=alias,id=n,cfg=c,measurement=timing,ratio=cpu,low=detailed['low'],high=detailed['high'],worst=detailed['worst'],peak=detailed['peak'],reference=detailed['ref']))
  cat0.append(z)
  if solo:
   roster.append(dict(id=alias,series='FD2',role='完全实验'if r['role']=='整族'else'子实验',part=r['role'],key='FD2/'+r['mode'],model=n,enabled=r['detail'],review=nums.get(mate,mate),full=nums[parent],macro='JVET_BJUT_FD2_MODE',switch=r['mode'],SPS=r['sps'],LB=z['LB_bd'],RA=z['RA_bd'],LB_CPU=z['LB_cpu'],RA_CPU=z['RA_cpu'],model_B='',notes='冻结 R1。'+(z['LB_method'] or '未计时')+'。命中权值量另见 catalog'))
 assert len(roster)==174 and len(cat0)==210
 write(tables/'register.csv',old+roster)
 write(tables/'catalog.csv',cat0);write(tables/'cpu.csv',extra)
 # One common variant per syntax. Keep all provider variants in the long table.
 more=[];j=idx(cat0,'id');deltas=idx(get('parts'),'id')
 for i,r in enumerate(get('choices')):
  assert r['atom']==atom(i)
  for h in cohorts:
   t=next(t for t,m in bins.items() if i in m);k=unitkey(h,t,1<<(i-bins[t].start))
   n=idstr(k);a=j[n,];w=deltas[n,]
   y=dict(number=nums[n],id=n,atom=atom(i),title=names[i],mode=a['mode'],use_X3=int(str(h)==info['X3']['route'][i]),use_X5=int(str(h)==info['X5']['route'][i]),full=w['parent'],less=w['drop'])
   for c in cfgs:
    b=hx.get((w['parent'],w['drop'],c),{})
    y.update({c+'_'+name0:value for name0,value in dict(bd=w[c],hold=a[c+'_hold'],marginal=w[c+'_last'],hold_marginal=b.get('bd_611_pct',''),count=w[c+'_win'],total=w[c+'_of'],cpu=a[c+'_cpu'],tables=a[c+'_hits'],weights_B=a[c+'_weights_B'],reads=a[c+'_loads'],peak=a[c+'_peak']).items()})
   more.append(y)
 write(tables/'subgroups.csv',more)
 # Contrasts using the same signal cost on both arms. No arithmetic addition of BD-rate.
 for t in bins:
  n=idstr(routes[f'X5_N{t}']);z=j[n,]
  z=dict(id=n,task=f'N{t}',label=labels[t],number=nums[n],mode=z['mode'],without=idstr(routes[f'X5_drop{t}']))
  for c in cfgs:
   z[c+'_single']=tx[n,'Current',c]['bd_611_pct'];z[c+'_last']=tx['X5',z['without'],c]['bd_611_pct']
   z[c+'_hold']=hx.get((n,'Current',c),{}).get('bd_611_pct','');z[c+'_hold_last']=hx.get(('X5',z['without'],c),{}).get('bd_611_pct','')
  cx.append(z)
 write(tables/'x5_effect.csv',cx)
 print(len(cat0),len(roster),len(extra),len(more),len(cx))
if __name__=='__main__':consolidate()
