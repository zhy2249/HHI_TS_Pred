from aggregate import *
import shutil
sup=p/'e10-n4nl'
folder=root/'combined';export=folder/'csv'
prev=p/'N1-N6-inventory/numbered/csv'
select=['catalog','overview','results','acceptance','branch','margins','direct','points','curves','size','work','timing','clock_points','timer','prefix','heads','integer_audit','native','iterations','observed','timer_plan','base','g3_model']
orig=['N6','N2','N5','N3']
def batch(d):return 'NL1' if d==root else 'NL4'
def flags(d):return 'JVET_BJUT_ATG_'+batch(d)
def getrows(d,n):return rows(d/'tables'/(n+'.csv'))
def combined(n):return rows(export/(n+'.csv'))
def combine():
 export.mkdir(exist_ok=True,parents=True)
 for k in select:
  a=[]
  for d0 in (root,sup):
   if k=='g3_model'and d0==sup:
    e=next(q for q in rows(d/'results/atg_e10_mixed/ma1/capacity.csv')if q['run']=='G3_O10')
    q0=[dict(task='4',method='G3_O10',tables=e['eligible_tables'],weights=e['table_B'])]
   else:q0=getrows(d0,k)
   for q in q0:
    if d0==sup and k in ('points','base') and q.get('id',q.get('method'))=='Current':continue
    a.append(dict(batch_id=batch(d0),**q))
  assert len(set(tuple(s)for s in a))==1,(k,set(tuple(s)for s in a))
  write(export/(k+'.csv'),a)
 for n in ['training','roles','features','off']:shutil.copyfile(tables/f'{n}.csv',export/f'{n}.csv')
 shutil.copyfile(meta/'catalog.csv',export/'input_cases.csv')
 write(export/'validation.csv',[dict(batch_id=batch(d0),**rd(d0/'tables/audit.json'))for d0 in (root,sup)])
 notes=[];compare={}
 for n in combined('overview'):
  q=n['id'];compare[q]=n
 registry=load('register')
 for n in combined('catalog'):
  if n['batch_id']=='NL1':continue
  r=compare[n['id']]
  registry.append(dict(id=n['id'],series=n['batch_id'],role=n['role'],part=n['part']+'·'+r['kind'],key=n['run'],model=n['model'],enabled=n['scope'],review=n['ref'],full=n['full'],macro=flags(sup),switch=n['mode'],SPS=n['SPS'],LB=r['LB_bd'],RA=r['RA_bd'],LB_CPU=r['LB_time'],RA_CPU=r['RA_time'],model_B=r['bytes'],notes='末位置非时域补充，X/Y/尾部。保留旧 N4 编号。'))
 registry.sort(key=lambda r:(r['id'][:2],'全单合减对'.index(r['id'][3]),r['id']))
 assert len(registry)==len(set(r['id']for r in registry))==685
 assert all(r['full']in set(q['id']for q in registry if q['role']=='完全实验')for r in registry)
 write(export/'register.csv',registry)
 hist=load('all_six');write(export/'historical_check.csv',hist)
 current=[x for x in hist if x['task']=='N1']
 for r in combined('acceptance'):
  current.append(dict(task=r['task'],id=r['id'],series=r['batch_id'],cfg=r['cfg'],model=compare[r['id']]['on'],bd=r['new_bd'],g3=r['old_bd'],vs_g3=r['direct'],wins=r['wins'],status='通过'if r['check']=='pass'else'未达',note='本轮实测'if r['task']!='N4'else '追加非时域版'))
 reg={r['id']:r for r in registry}
 for q in current:
  x=reg[q['id']]
  q.update(time=x[q['cfg']+'_CPU'],macro=x['macro'],mode=x['switch'],SPS=x['SPS'],model_B=x['model_B'])
 current.sort(key=lambda r:(r['task'],r['cfg']))
 assert len(current)==12 and all(float(s['vs_g3'])<=0 and float(s['bd'])<=float(s['g3'])for s in current)
 write(export/'all_six.csv',current)
 assert len(combined('points'))==358*16+16*6
 assert len(combined('curves'))==358*8+20
 print('combined',len(registry),len(combined('direct')),len(combined('points')),len(combined('branch')))
 reportrows=[]
 for d0 in [root,sup]:
  for q in getrows(d0,'results'):
   if not q['id'].endswith('全01')and q['id']!='N4-全03':continue
   for k in ['BQMall','Johnny']:
    a=next(x for x in getrows(d0,'curves')if x['id']==q['id']and x['cfg']==q['cfg']and x['title']==k and x['ref']=='G3-'+q['id'][:2])
    reportrows.append(dict(id=q['id'],cfg=q['cfg'],seq=k,vs_current=q[k],vs_g3=a['bd_611_pct']))
 write(export/'by_content.csv',reportrows)
def nb(t):return 'N'+str(t)
if __name__=='__main__':combine()

