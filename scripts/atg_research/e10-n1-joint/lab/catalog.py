from play import *
docs=d/'atg_e10_mixed';results=d/'results/atg_e10_mixed'
panel={'main':'主窗','hold':'补窗','extra':'追加窗'}
legend={'R':'原组三 R1','SF':'上一轮 U6','A':'纯时域 R1','W':'非时域 R1','H':'高收益独选','B':'均衡独选','L':'轻量独选','H56':'联合筛选 56 表','L28':'轻量共享 28 表','L27':'轻量共享 27 表','L40':'轻量共享 40 表','H78':'联合筛选 78 表','B56':'均衡共享 56 表','BX':'原首项与新共享表','CX':'仅替换首项 H56','UX':'U6 与 H56 后三项','Pr':'U6 与末项精简','X32':'偏重首项 32 表','X28':'偏重后三项'}
zh=['是否划分','四叉划分','水平或垂直','二叉或三叉']
scope={'joint':'完整 N1','single':'单开','drop':'整族去一','pair':'两项联合','swap':'放回原 N1','merge':'并入整模'}
studies=['R','SF','H','B','L','H78','H56','B56','Pr','L40','L28','L27']
def register():
 old=oldtab('register');assert len(old)==987
 oldnums={q['id']:q['number']for q in fd('catalog')};oldnums.update({q['short']:q['number']for q in oldtab('catalog')if q['short']in ('U6','N1-U6')})
 nums={};limit=cc.Counter()
 for x in old:
  z=re.fullmatch(r'(N1-\D)(\d+)',x['id'])
  if z:limit[z[1]]=max(limit[z[1]],int(z[2]))
 for q in modes:
  if q['parent']in oldnums and oldnums[q['parent']].startswith('N1-'):
   nums[q['name']]=oldnums[q['parent']]
  elif q['scope']!='0':nums[q['name']]='NJ1-'+q['name']
  else:
   tag='N1-'+{'joint':'全','single':'单','pair':'合','swap':'对','drop':'减'}[q['role']]
   limit[tag]+=1;nums[q['name']]=tag+f'{limit[tag]:02d}'
 assert len(set(nums.values()))==len(nums)
 prior={r['id'] for r in old}
 tests0=idx(get('summary'),'name','window','cfg')
 clocks=idx(get('timing'),'block','trial','ref','cfg')if (tables/'timing.csv').exists()else{}
 cat0=[];new=[];links=[]
 for q in modes:
  s=q['name'];n=q['family'];b=next((t for t in ('main','joint','single','integration')if (t,s,'Current','LB')in clocks),'')
  x=dict(number=nums[s],**q,desc=legend[n],profile=scope[q['role']],timing=b)
  for w,c in itertools.product(sets,cfgs):
   z=tests0.get((s,w,c),{});x[w+'_'+c]=z.get('bd','');x[w+'_'+c+'_gain']=z.get('increment','')
  for c in cfgs:
   z=clocks.get((b,s,'Current',c),{});x[c+'_cpu']=z.get('pct','')
  cat0.append(x)
  if nums[s]in prior or q['scope']!='0':continue
  base='R-ALL' if q['role']=='swap'else'R-'+q['part']
  r0=nums.get(aliases.get(base,base),'Current')
  new.append(dict(id=nums[s],series='NJ1',role='完全实验' if q['role']=='joint' else'子实验',part=x['profile'],key='NJ1/'+q['id'],model=s,enabled=q['sizes']+' 张（去重 '+q['tables']+'）',review=r0,full=nums[n+'-ALL'],macro='JVET_BJUT_NJ1_MODE',switch=q['id'],SPS=q['sps'],LB=x['main_LB'],RA=x['main_RA'],LB_CPU=x['LB_cpu'],RA_CPU=x['RA_cpu'],model_B='',notes='R1 冻结。权值字节另见 catalog。计时 '+(b or '未测')))
 assert len(set(t['id'] for t in old+new))==len(old)+len(new)
 write(tables/'catalog.csv',cat0);write(tables/'register.csv',old+new)
 for q in get('aliases'):
  links.append(dict(**q,number=nums[q['name']]))
 write(tables/'links.csv',links)
 usage=idx(get('resources'),'family');tab0=idx(cat0,'name');ch=[]
 for q in get('attribution'):
  z=tab0[q['solo'],]
  ch.append(dict(**q,number=z['number'],w1=z['trail'],LB_cpu=z['LB_cpu'] if q['window']=='main'else'',RA_cpu=z['RA_cpu']if q['window']=='main'else''))
 write(tables/'per_task.csv',ch)
 cx=[]
 for f in legend:
  z=tab0[f+'-ALL',]
  cx.append(dict(**usage[f,],number=z['number'],title=legend[f],timing=z['timing'],LB_cpu=z['LB_cpu'],RA_cpu=z['RA_cpu'],holdLB=z['hold_LB'],holdRA=z['hold_RA'],extraLB=z['extra_LB'],extraRA=z['extra_RA']))
 write(tables/'complete.csv',cx);print('registered',len(new),len(old)+len(new))
def inspect_cost():
 v=get('cpu');z=[]
 for u in ('main','joint','single','integration'):
  for c in cfgs:
   bins=cc.defaultdict(list)
   for q in v:
    if q['cfg']==c and q['block']==u and q['name']=='Current'and q['round']!='0':bins[q['case']].append(float(q['cpu']))
   ratios=[100*r/stats.median(g)for g in bins.values()for r in g]
   w=stats.quantiles(ratios,n=10,method='inclusive')
   z.append(dict(block=u,cfg=c,n=len(ratios),p10=w[0],p90=w[-1]))
 write(tables/'variation.csv',z)
if __name__=='__main__':
 register()
 if (tables/'cpu.csv').exists():inspect_cost()
