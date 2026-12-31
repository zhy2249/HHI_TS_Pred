from combine import *
def finalize():
 shutil.copyfile(meta/'catalog.csv',tables/'main_cases.csv')
 shutil.copyfile(p/'e10-n1v6/tables/hold_catalog.csv',tables/'hold_cases.csv')
 shutil.copyfile(root/'holdout/observer.json',tables/'observer.json')
 write(tables/'er1_clock.csv',[v for v in arch('clock_points') if v['stage'] in ('Current','R1')])
 write(tables/'traces.csv',[dict(window=group,**v)for group in ('main','hold')for v in [dict(cases=len(get(group+'_cases')),modes=210,points=3360,original=384 if group=='main'else 0,round_trip=3360)]])
 assert len(get('cpu1'))==2144 and len(get('cpu0'))==736 and len(get('prefix'))==420
 assert len(get('hold_check'))==16
 assert all(len(x['verified'].split())==3 and int(x['frames'])in (33,32)for x in get('hold_check'))
 assert len(get('off'))==9 and len(get('code'))==324
 v=idx(get('versions'),'mode');v0=idx(get('points'),'case','mode')
 for q in get('prefix'):
  assert q['stream']==v0[q['case'],str(info[q['method']]['mode'])]['digest']and q['status']=='0'
 assert all(k['route']==v[k['mode'],]['route'] for k in rows(proj/'FD2-modes.csv'))
 steps=[]
 for a in sorted((proj/'source').rglob('*')):
  if not a.is_file():continue
  w=a.relative_to(proj);r=E/'G3'/w
  if sha(a)!=sha(r):steps.append(dict(path=w,old=sha(r),new=sha(a)))
 write(tables/'changes.csv',steps)
 amounts=[]
 for ch in ['cpu0','cpu1']:
  a=get(ch);by=cc.defaultdict(list)
  for q in a:
   if q['id']=='Current' and int(q['round'])>int(ch=='cpu0'):by[q['case']].append(float(q['cpu']))
  for c in cfgs:
   z=[100*u/stats.median(v)for k,v in by.items()if k.startswith(c)for u in v]
   t=stats.quantiles(z,n=10,method='inclusive')
   amounts.append(dict(block=ch,cfg=c,n=len(z),p10=t[0],p90=t[8]))
 write(tables/'variation.csv',amounts)
 for key in ('LB','RA'):
  r=get('subgroups');print(key,[(k,sum(float(v[key+'_'+k])<0 for v in r))for k in ['bd','hold','marginal','hold_marginal']])
 print('stable singles',sum(all(float(q[c+'_'+k])<0 for k in ['bd','hold']for c in cfgs)for q in r))
 print('stable X3 singles',[q['id']for q in r if q['use_X3']=='1' and all(float(q[c+'_'+k])<0 for k in ['bd','hold']for c in cfgs)])
 print('stable X3 leading',[q['id']for q in r if q['use_X3']=='1' and all(float(q[c+'_'+k])<0 for k in ['marginal','hold_marginal']for c in cfgs)])
if __name__=='__main__':finalize()
