from extend import *
import rate
release=root/'release';pub=d/'atg_e10_mixed';rd0=d/'results/atg_e10_mixed'
contexts=['SF','N1','Six','Full','X7','X3']
windows0=['main','hold','extra'];countries=['LB','RA']
def summary():
 v=extended();v=[dict((k,z[k])for k in plans[0])for z in v]
 assert len(v)==214
 w0=get('points')+get('signal_points')+get('diag_points')+get('post_points')
 c0=get('check_points')+get('post_extra_points')
 assert len(w0)==214*32 and len(c0)==47*16
 write(tables/'rd.csv',w0+c0)
 # Calculate all paired comparisons in a single ledger path on the two original panels.
 r1=rate.windows;r2=rate.source0;rw=rate.wds
 rate.calculate(w0,v,get('families_ablation'),'joined_')
 rate.source0=idx(get('check_capture'),'case');rate.windows={q['case']:q for q in get('check_cases')};rate.wds=['extra']
 rate.calculate(c0,[r for r in v if r['short']in {q['short']for q in c0}],[u for u in get('families_ablation')if u['name']=='T9'],'later_')
 rate.source0=r2;rate.windows=r1;rate.wds=rw
 for stem in ['curves','direct','increments']:
  write(tables/'rd_{}.csv'.format(stem),get('joined_'+stem)+get('later_'+stem))
 p0=idx(get('rd'),'short','case')
 detail=[];fg=idx(get('rd_direct'),'trial','ref','window','cfg')
 for q in v:
  u=q['short'];parent=q['parent']
  for panel in windows0:
   for cfg in countries:
    ids=[t['case']for t in get('capture')+get('check_capture')if t['window']==panel and t['cfg']==cfg]
    rows0=[p0[u,k]for k in ids if (u,k)in p0]
    if not rows0:continue
    assert len(rows0)==8
    total=lambda k:sum(int(z[k])for z in rows0)
    x=fg[u,'Current',panel,cfg];a0=fg[u,parent,panel,cfg]
    r=dict(short=u,mode=q['id'],scope=q['scope_name'],window=panel,cfg=cfg,y=x['bd_y_pct'],u=x['bd_u_pct'],v=x['bd_v_pct'],bd=x['bd_611_pct'],ref=parent,increment=a0['bd_611_pct'],wins=a0['wins'],ties=a0['ties'],base_n=q['n'],weight_B=q['weight_B'],regular=total('regular'),split=total('events'),loads=total('reads'),peak=max(int(z['peak'])for z in rows0),per_flag=total('reads')/total('events'),per_bin=total('reads')/total('regular'),changed=total('changed'))
    detail.append(r)
 write(tables/'rd_summary.csv',detail)
 # Capture application scope and source values for each panel.
 src0={r['case']:r for r in fd('main_cases')+fd('hold_cases')+get('check_cases')}
 cases1=[]
 for q in get('capture')+get('check_capture'):
  k=q['case'];s=p0['C',k]
  cases1.append(dict(**q,start=s['start'],fps=s['fps'],ip=src0[k]['ip'],ref_bits=s['ref_bits'],ref_rate=s['ref_rate'],y=s['y'],u=s['u'],v=s['v'],log=src0[k]['log']))
 write(tables/'cases.csv',cases1)
 assert len(cases1)==48
 write(tables/'model_identity.csv',fd('frozen'))
 write(tables/'builds.csv',[dict(file=str(q.relative_to(plus)),bytes=q.stat().st_size,sha=sha(q))for q in sorted((plus/'source').rglob('*'))if q.is_file()])
def finaltimes():
 for item in ('elapsed','rounds','timing','cpu'):
  write(tables/(item+'.csv'),sum([get(item+'_'+a)for a in ['head','more','scope','ext']],[]))
 raw=get('cpu');d0=[]
 for st in ('head','more','scope','ext'):
  for c in countries:
   ss=cc.defaultdict(list)
   for q in raw:
    if q['part']==st and q['cfg']==c and q['id']=='Current'and int(q['round']):
     ss[q['case']].append(float(q['cpu']))
   vals=[100*y/stats.median(a)for a in ss.values() for y in a]
   tf=stats.quantiles(vals,n=10,method='inclusive')
   d0.append(dict(part=st,cfg=c,n=len(vals),p10=tf[0],p90=tf[-1]))
 write(tables/'variation.csv',d0)
def register():
 hist=fd('register');assert len(hist)==859
 codes=cc.Counter();added=[];aliases={'C':'N1-单49','A':'N1-单47','B':'N1-单48','N1-C':'N1-全15'}
 for s in hist:
  a=re.fullmatch(r'(N1-[^\d])(\d+)',s['id'])
  if a:codes[a[1]]=max(codes[a[1]],int(a[2]))
 base0=idx(get('rd_summary'),'short','window','cfg');tim=idx(get('timing'),'id','ref','part','cfg')
 ver=[];avail=idx(get('ext_decode'),'id','case') if False else []
 for a in get('all_modes'):
  k=a['short'];label=a['role'];incl=a['scope_name']
  if incl=='SF' and k not in aliases:
   if label=='replace' or label=='single' or label=='posthoc':key0='合'
   elif label in ('mapping','signal'):key0='对'
   elif int(a['n'])==1:key0='单'
   else:key0='减'if not int(a['A'])and not int(a['B'])else '合'
   tag='N1-'+key0;codes[tag]+=1;aliases[k]=tag+f'{codes[tag]:02d}'
  if incl=='N1'and k not in aliases:
   codes['N1-全']+=1;aliases[k]='N1-全'+f'{codes["N1-全"]:02d}'
  unique=aliases.get(k,'SF1-'+k)
  v0=dict(number=unique,short=k,mode=a['id'],sps=a['sps'],role=label,scope=incl,ref=a['parent'],a=a['A'],b=a['B'],c=a['C'],tables=a['n'],weight_B=a['weight_B'],W1_history=a['trail'],plus=a['added'],minus=a['removed'],tables_on=a['keys'])
  for wd in windows0:
   for cfg in countries:
    q=base0.get((k,wd,cfg),{});v0[wd+'_'+cfg]=q.get('bd','');v0[wd+'_'+cfg+'_delta']=q.get('increment','')
  for st in ('head','more','scope','ext'):
   for cfg in countries:v0[st+'_'+cfg+'_cpu']=tim.get((k,'Current',st,cfg),{}).get('pct','')
  ver.append(v0)
  if not unique.startswith('N1-')or k in ['A','B','C','N1-C']:continue
  use=next((s for s in ('ext','head','more','scope')if (k,'Current',s,'LB')in tim),'')
  added.append(dict(id=unique,series='SF1',role='完全实验'if incl=='N1' else '子实验',part=label,key='SF1/'+a['id'],model=k,enabled='SplitFlag '+a['keys'],review='N1-全15'if incl=='N1'else'N1-单49',full=unique if incl=='N1'else'N1-全15',macro='JVET_BJUT_SF1_MODE',switch=a['id'],SPS=a['sps'],LB=v0['main_LB'],RA=v0['main_RA'],LB_CPU=v0.get(use+'_LB_cpu',''),RA_CPU=v0.get(use+'_RA_cpu',''),model_B='',notes='R1 冻结。'+('同构建 '+use if use else'未单独计时')+'。权值量仅计 SplitFlag，见 SF1 catalog。'))
 assert len(set(x['id']for x in hist+added))==len(hist)+len(added)
 write(tables/'register.csv',hist+added);write(tables/'catalog.csv',ver)
 print('registered',len(hist),len(added),len(ver))
if __name__=='__main__':
 if 'summary'in sys.argv:summary()
 if 'final'in sys.argv:finaltimes();register()
