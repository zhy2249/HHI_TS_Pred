from clock import *
from sense import assign,names0
def getpoints():
 raw=read('timings');plan=read('schedule');table=idx(raw,'case','idx')
 assert len(plan)==len(raw)==3904
 for t in plan:
  q=table[t['case'],t['idx']]
  assert all(q[j]==v for j,v in t.items()) and q['status']=='0'and q['verified']==cat[t['case']]['frames']
 reference=idx(read('points'),'case','method')
 by=cc.defaultdict(list)
 for q in raw:
  m0=q['method'];k=q['case'];src=reference.get((k,'R3_six' if q['stage']=='Slim'else m0))
  assert (src and q['stream']==src['digest']) or(m0 in ('Current','fallback','off')and q['stream']==cat[k]['source'])
  if q['round']!='W':by[m0,k].append(q)
 return by
def time_stats():
 x=getpoints()
 def series(z,key,n=0):
  return [float(v['cpu'])for v in x[z,key]if not n or int(v['round'])==n]
 def med(m,k,j=0):return stats.median(series(m,k,j))
 def ratio(m,keys,n=0,b='Current'):
  return 100*sum(med(m,k,n)for k in keys)/sum(med(b,k,n)for k in keys)
 out=[];detail=[];rounds=[];jitter=[]
 for c in cfgs:
  ks=[k for k in cat if cat[k]['config']==c]
  pcts=[100*t/med('Current',k)for k in ks for t in series('Current',k)]
  rng=stats.quantiles(pcts,n=10,method='inclusive');jitter.append(dict(cfg=c,repeats=len(pcts),p10=rng[0],p50=rng[4],p90=rng[8]))
  for z,g,t in [current]+focus+minor:
   h=title(z,g,t);n=4 if (z,g,t)not in minor else 2
   base=dict(cfg=c,stage=z,group=g,task=t,method=h,rounds=n)
   subset=[]
   for k in ks:
    sample=x[h,k]
    if z!='Current':assert len(sample)==n
    assert len({t['core']for t in sample+x['Current',k]})==1
    rec=dict(**base,case=k,title=cat[k]['sequence'],qp=cat[k]['qp'],core=sample[0]['core'],cpu=med(h,k),ref=med('Current',k),ratio=ratio(h,[k]),vs_fallback=ratio(h,[k],0,'fallback'),kib=max(int(t['kib'])for t in sample),**{f'R{j}':ratio(h,[k],j) if j<=n else ''for j in range(1,5)})
    subset.append(rec);detail.append(rec)
   for j in range(1,n+1):rounds.append(dict(**base,repeat=j,ratio=ratio(h,ks,j)))
   worst=max(subset,key=lambda q:q['ratio']);rmin,rmax=(op(q['ratio']for q in rounds[-n:])for op in (min,max))
   ans=dict(**base,cpu=sum(med(h,k)for k in ks),ref=sum(med('Current',k)for k in ks),ratio=ratio(h,ks),vs_fallback=ratio(h,ks,0,'fallback'),vs_off=ratio(h,ks,0,'off'),low=rmin,high=rmax,worst=worst['case'],peak=worst['ratio'],kib=max(a['kib']for a in subset),**{seq:ratio(h,[k for k in ks if cat[k]['sequence']==seq])for seq in ['BQMall','Johnny']},**{f'Q{q}':ratio(h,[k for k in ks if int(cat[k]['qp'])==q])for q in [22,27,32,37]})
   out.append(ans)
   if t in (0,7):print(c,h,*(round(ans[j],2)for j in ('ratio','low','high','peak')))
 for nm,a in [('timing',out),('clock_points',detail),('rounds',rounds),('jitter',jitter)]:write(tables/(nm+'.csv'),a)
def counts():
 source=read('capture');rows0=[];labels0=[]
 for g in gs:
  for corpus in ['legacy','bvi']:
   vv=read('collect_'+corpus+str(g))
   labels0+=vv
   a=rows(root/'models'/f'{corpus}{g}.inl.csv')
   assert sum(int(t['tables'])for t in a)==[0,151,286,354][g]
   assert sum(int(t['sample'])for t in a)==sum(int(t['kept'])for t in vv)
   rows0.append(dict(stage='R1'if corpus=='bvi'else'H',group=g,points=len(vv),frames=sum(int(t['frames'])for t in vv),events=sum(int(t['active'])for t in vv),kept=sum(int(t['kept'])for t in vv),tables=sum(int(t['tables'])for t in a),model=sha(root/'models'/f'{corpus}{g}.inl')))
 write(tables/'fixed_training.csv',rows0);write(tables/'archived.csv',labels0)
 dp=[]
 for i in range(14):
  subset=[q for q in source if int(q['bank'])==i]
  dp.append(dict(bank=i,task=assign[i],name=names0[i],population=sum(int(q['events'])for q in subset),total=sum(int(q['sample'])for q in subset),dev=sum(int(q['sample'])for q in subset if q['role']=='dev'),train=sum(int(q['sample'])for q in subset if q['role']=='train')))
 write(tables/'open_training.csv',dp)
def resources():
 tasks=read('work');bk=idx(read('banks'),'stage','bank')
 out=[];work=[];support=[]
 defs0=idx(read('resources'),'stage','task')
 for z,g in stages:
  for cfg in cfgs:
   items=[r for r in tasks if int(r['level'])==g and r['cfg']==cfg]
   assert len(items)==112
   full=sum(int(r['total'])for r in items if int(r['bank'])==0)
   for i in range(14):
    seg=[r for r in items if int(r['bank'])==i]
    def sum0(k):return sum(float(q[k])for q in seg)
    hits=int(sum0('count'));saved=sum0('base_cost')-sum0('model_cost')
    work.append(dict(stage=z,cfg=cfg,bank=i,target=names0[i],task=assign[i],bins=hits,changed=int(sum0('changed')),local_saved_bits=saved,local_pct=100*saved/sum0('base_cost'),avg_checks=sum0('tests')/hits,max_checks=max(int(q['peak'])for q in seg)))
   for t in range(1,8):
    seg=[r for r in items if t==7 or assign[int(r['bank'])]==t]
    hit=sum0('count');saved=sum0('base_cost')-sum0('model_cost');test=sum0('tests')
    leaf=sum(int(r['count'])*int(bk[z,r['bank']]['trees'])for r in seg)
    out.append(dict(cfg=cfg,**defs0[z,str(t)],target_bins=int(hit),regular=full,tests_per_bin=test/full,tests_per_target=test/hit,max_tests=max(int(q['peak'])for q in seg),leaves_per_bin=leaf/full,leaves_per_target=leaf/hit,local_saved=saved))
 write(tables/'complexity.csv',out);write(tables/'targets.csv',work)
if __name__=='__main__':
 counts()
 if 'resources'in sys.argv:resources()
 if 'time'in sys.argv:time_stats()
