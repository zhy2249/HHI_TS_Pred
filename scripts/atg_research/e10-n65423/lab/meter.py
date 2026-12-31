from rd import *
from measure import important,desc
def table(q):return rows(tables/(q+'.csv'))
def summarize(g):
 ar=table(f'timings{g}');plan=[q for q in table('schedule') if q['group']==str(g)]
 assert len(ar)==len(plan)
 z=by(ar,'case','ord')
 for q in plan:
  r=z[q['case'],q['ord']]
  assert all(r[k]==v for k,v in q.items()) and r['status']=='0'and r['verified']==cat[q['case']]['frames']
 grouped=cc.defaultdict(list)
 for q in ar:
  if q['round']!='W':grouped[q['case'],int(q['mask'])].append(q)
 def med(k,i,j=0):
  return stats.median(float(r['cpu'])for r in grouped[k,i]if not j or int(r['round'])==j)
 summary=[];points=[];rounds=[];jitter=[]
 for c in cfs:
  cohort=[k for k,v in cat.items()if v['config']==c]
  baseDist=[float(v['cpu'])/med(k,0)*100 for k in cohort for v in grouped[k,0]]
  assert len(baseDist)==96
  deciles=stats.quantiles(baseDist,n=10,method='inclusive')
  jitter.append(dict(group=g,cfg=c,ref_runs=len(baseDist),P10=deciles[0],P50=deciles[4],P90=deciles[8]))
  for i in [0,-1,-2]+masks(g):
   nr=4 if i<=0 or i in important(g) else 2
   def ratio(sel,j=0,ref=0):
    return 100*sum(med(k,i,j)for k in sel)/sum(med(k,ref,j)for k in sel)
   title=dict(group=g,cfg=c,mask=i,method=desc(g,i),rounds=nr)
   for j in range(1,nr+1):
    rounds.append(dict(**title,repeat=j,ratio=ratio(cohort,j),cpu=sum(med(k,i,j)for k in cohort),ref=sum(med(k,0,j)for k in cohort)))
   samples=rounds[-nr:];scope=[]
   for k in cohort:
    v=grouped[k,i];assert len(v)==(12 if i==0 else nr)
    assert len({q['core']for q in v+grouped[k,0]})==1
    w=dict(**title,case=k,seq=v[0]['seq'],qp=v[0]['qp'],core=v[0]['core'],cpu=med(k,i),ref=med(k,0),ratio=ratio([k]),vs_off=ratio([k],ref=-2),vs_fallback=ratio([k],ref=-1),kib=max(int(t['kib'])for t in v),**{f'R{j}':ratio([k],j)if j<=nr else''for j in range(1,5)})
    points.append(w);scope.append(w)
   worst=max(scope,key=lambda w:w['ratio'])
   row=dict(**title,cpu=sum(med(k,i)for k in cohort),ref=sum(med(k,0)for k in cohort),ratio=ratio(cohort),vs_off=ratio(cohort,ref=-2),vs_fallback=ratio(cohort,ref=-1),low=min(t['ratio']for t in samples),high=max(t['ratio']for t in samples),**{s:ratio([k for k in cohort if cat[k]['sequence']==s])for s in seqs},**{f'Q{qp}':ratio([k for k in cohort if int(cat[k]['qp'])==qp])for qp in qps},worst=worst['case'],worst_pct=worst['ratio'],kib=max(w['kib']for w in scope))
   summary.append(row)
   if i in bits(g)+[mx(g),-1,-2,32]:print(g,c,desc(g,i),*[round(row[t],2)for t in ['ratio','low','high','worst_pct','vs_fallback']])
 for nm,q in [('clock_summary',summary),('clock_points',points),('clock_rounds',rounds),('clock_jitter',jitter)]:write(tables/f'{nm}{g}.csv',q)
def resources():
 allwork=table('work');models=table('banks')
 overview=[];symbols=[]
 for g in order:
  for cfg in cfs:
   rows0=[r for r in allwork if r['group']==str(g)and cat[r['case']]['config']==cfg]
   def total(a,col):return sum(float(q[col])for q in a)
   a=[r for r in rows0 if r['mask']=='0']
   for m in masks(g):
    b=[r for r in rows0 if r['mask']==str(m)]
    assert len(b)==len(a)==32
    mask=15 if m in (33,34)else m
    banks=[r for r in models if int(r['group'])==g and int(r['mask'])==mask and refslot(g,m,int(r['kind']))]
    events=0;local=0;reduced=0
    for k in range(qty[g]):
     v=[r for r in a if int(r['kind'])==k];u=[r for r in b if int(r['kind'])==k]
     n=int(total(v,'regular'));ref=total(v,'range_cost');now=total(u,'range_cost')
     if refslot(g,m,k):
      local+=ref;reduced+=ref-now;events+=n
     else:assert total(u,'change')==0 and total(u,'tests')==0,(g,cfg,m,k)
     symbols.append(dict(group=g,cfg=cfg,mask=m,method=name(g,m),kind=k,target=targets[g][k],events=n,used=int(total(u,'active')),changed=int(total(u,'change')),original_cost=ref,new_cost=now,saved_bits=ref-now,local_pct=100*(ref-now)/ref if ref else'',tests=int(total(u,'tests'))))
    regs=int(total([r for r in b if r['kind']=='0'],'reg_total'))
    leaves=int(total(b,'leaf_reads'));checks=int(total(b,'tests'))
    overview.append(dict(group=g,cfg=cfg,mask=m,method=name(g,m),bank_trees=int(total(banks,'trees')),nodes=int(total(banks,'nodes')),node_B=int(total(banks,'bytes')),model_B=int(total(banks,'bytes'))+32+388,regular=regs,events=events,active=int(total(b,'active')),change=int(total(b,'change')),coverage_pct=100*total(b,'active')/events,checks_target=checks/events,checks_regular=checks/regs,max_checks=max(int(r['max_checks'])for r in b),leaves_target=leaves/events,leaves_regular=leaves/regs,local_saved=reduced,local_pct=100*reduced/local))
 write(tables/'resources.csv',overview);write(tables/'symbols.csv',symbols)
def trainstats():
 a=[r for r in table('pop')if r['role']=='bvi']
 out=[]
 for g in order:
  for cf0 in ['LB','RA','all']:
   v=[r for r in a if int(r['task'])==g and (cf0=='all'or r['cfg']==cf0)]
   for h in [-1,*range(qty[g])]:
    z=[r for r in v if h<0 or int(r['kind'])==h]
    n=sum(int(r['n'])for r in z);prev=sum(min(int(r['n']),768)for r in z);kept=sum(int(r['kept'])for r in z)
    assert kept==sum(min(int(r['n']),4096)for r in z)
    out.append(dict(group=g,cfg=cf0,kind=h,title=targets[g][h]if h>=0 else'含根标志'if g==3 else'全部',events=n,cap768=prev,fit=kept,multiple=kept/prev))
 write(tables/'training.csv',out)
def merge():
 for nm in ('clock_summary','clock_points','clock_rounds','clock_jitter'):
  write(tables/(nm+'.csv'),sum([table(nm+str(g))for g in order],[]))
if __name__=='__main__':
 resources();trainstats()
 if 'timing'in sys.argv:
  for g in order:
   while not(tables/f'timings{g}.csv').exists():time.sleep(10)
   summarize(g)
  merge()
