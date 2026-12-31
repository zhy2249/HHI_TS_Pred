from params import *
from measure import prog
modes=[0,-1,-2,-3,-4]+list(range(1,65))
def clock():
 plan=read('schedule');raw=read('timings')
 assert len(plan)==len(raw)==3824
 table=ix(raw,'case','ord');refs=ix(read('points'),'case','mode')
 binaries={i:sha(prog(i))for i in [0,-1,-2,-3,-4,1]}
 by=cc.defaultdict(list)
 for p0 in plan:
  k=p0['case'];v=table[k,p0['ord']];i=int(v['mode'])
  assert all(p0[t]==v[t]for t in p0)
  assert v['verified']==cat[k]['frames']and v['status']=='0'
  assert v['binary']==binaries[min(i,1)]and v['stream']==refs[k,str(43 if i==-4 else 63 if i==-3 else max(i,0))]['stream']
  if v['round']!='W':by[k,i].append(v)
 def med(k,i,j=0):
  return stats.median(float(v['cpu'])for v in by[k,i]if not j or v['round']==str(j))
 def total(keys,i,j=0):return sum(med(k,i,j)for k in keys)
 def rat(keys,i,base=0,j=0):return 100*total(keys,i,j)/total(keys,base,j)
 ar=[];detail=[];reps=[];jitter=[];pair=[]
 for c in cfgs:
  ks=[k for k in cat if cat[k]['config']==c];assert len(ks)==8
  ref=[float(v['cpu'])*100/med(k,0)for k in ks for v in by[k,0]]
  assert len(ref)==192
  qs=stats.quantiles(ref,n=10,method='inclusive')
  jitter.append(dict(cfg=c,repeats=len(ref),p10=qs[0],p50=qs[4],p90=qs[-1]))
  for i in modes:
   n=4 if i<=0 or mask(i)in important()else 2
   b=dict(cfg=c,mode=i,method=prof(i),rounds=n);part=[]
   for k in ks:
    samples=by[k,i]
    assert len(samples)==(24 if i==0 else n)
    assert len({q['core']for q in samples+by[k,0]})==1
    a=dict(**b,case=k,seq=cat[k]['sequence'],qp=cat[k]['qp'],core=samples[0]['core'],cpu=med(k,i),ref=med(k,0),ratio=rat([k],i),kib=max(int(z['kib'])for z in samples),**{f'R{j}':rat([k],i,j=j)if j<=n else'' for j in range(1,5)})
    part.append(a);detail.append(a)
   for j in range(1,n+1):
    reps.append(dict(**b,repeat=j,cpu=total(ks,i,j),ref=total(ks,0,j),ratio=rat(ks,i,j=j)))
   spread=[r['ratio']for r in reps[-n:]];peak=max(part,key=lambda t:t['ratio'])
   row=dict(**b,cpu=total(ks,i),ref=total(ks,0),ratio=rat(ks,i),vs_off=rat(ks,i,-2),vs_fallback=rat(ks,i,-1),low=min(spread),high=max(spread),peak=peak['ratio'],worst=peak['case'],kib=max(t['kib']for t in part),**{s:rat([k for k in ks if cat[k]['sequence']==s],i)for s in ('BQMall','Johnny')},**{f'Q{j}':rat([k for k in ks if int(cat[k]['qp'])==j],i)for j in (22,27,32,37)})
   ar.append(row)
   if i<1 or mask(i)in important():print(c,prof(i),*[round(row[t],2)for t in ('ratio','low','high','peak')])
  for q in read('increments'):
   if q['cfg']!=c:continue
   i=num(q['variant'],int(q['after']));k=num(q['variant'],int(q['prior']))if int(q['prior'])else 0
   pair.append(dict(**q,cpu_delta=total(ks,i)-total(ks,k),vs_prior=rat(ks,i,k),cost_change_pp=rat(ks,i)-rat(ks,k)))
 for f,r in [('timing',ar),('clock_points',detail),('rounds',reps),('jitter',jitter),('increment_time',pair)]:write(tables/(f+'.csv'),r)
def ops():
 traces0=read('costs');models0=ix(read('catalog_models'),'mode')
 vals=ix(read('summary'),'cfg','candidate','reference')
 scales=ix(read('timing'),'cfg','method')if(tables/'timing.csv').exists()else{}
 ws=[];a=[];rs=[]
 for c in cfgs:
  ref=[q for q in traces0 if q['cfg']==c and q['mode']=='0']
  weights={}
  for j in range(4):
   rows0=[t for t in ref if int(t['kind'])==j];assert len(rows0)==8
   weights[j]=sum(float(t['range_cost'])for t in rows0)
  for i in range(1,65):
   model=models0[str(i),];sk=[r for r in traces0 if r['cfg']==c and int(r['mode'])==i];assert len(sk)==32
   def cnt(h):return sum(int(q[h])for q in sk)
   b=cnt('regular');nz=cnt('active');tot=sum(int(t['reg_total'])for t in sk if t['kind']=='0')
   assert b==sum(int(t['regular'])for t in ref)
   z=dict(**model,cfg=c,targets=b,total=tot,active=nz,changed=cnt('change'),checks=cnt('tests'),reads=cnt('score_reads'),test_target=cnt('tests')/b,read_target=cnt('score_reads')/b,peak_checks=max(int(q['max_checks'])for q in sk),test_regular=cnt('tests')/tot,read_regular=cnt('score_reads')/tot)
   if i>32:assert z['test_target']==6*z['reads']/b
   ws.append(z)
   for j in range(4):
    group=[r for r in sk if int(r['kind'])==j];r0=weights[j];r1=sum(float(v['range_cost'])for v in group)
    rs.append(dict(cfg=c,mode=i,method=prof(i),axis=j,target=axes[j],hits=sum(int(v['regular'])for v in group),active=sum(int(v['active'])for v in group),ref=r0,actual=r1,saved_bits=r0-r1,local_pct=100*(r1/r0-1)))
 for i in range(1,65):
  m=mask(i);desc=models0[str(i),].copy()
  for c in cfgs:
   v=vals[c,prof(i),'Current'];u=scales.get((c,prof(i)),{})
   desc.update({c:v['bd_611_pct'],c+'_time':u.get('ratio',''),c+'_wins':v['wins'],c+'_peak':u.get('peak',''),c+'_Y':v['bd_y_pct'],c+'_U':v['bd_u_pct'],c+'_V':v['bd_v_pct'],c+'_prev':vals[c,prof(i),'old_'+name(m)]['bd_611_pct'],c+'_lite_vs_full':vals[c,prof(i),'H_'+name(m)]['bd_611_pct'] if i>32 else''})
  a.append(desc)
 for f,r in [('resources',ws),('symbols',rs),('overview',a)]:write(tables/(f+'.csv'),r)
def samples():
 out=[]
 for role0 in ('fit','dev','all','test'):
  for c in (*cfgs,'all'):
   z=read('test_trace')if role0=='test'else read('samples')
   a=[q for q in z if (q['role']==role0 or role0=='all')and (q['cfg']==c or c=='all')]
   v={q['case']:q for q in a}
   out.append(dict(role=role0,cfg=c,contents=len(set(k[:2]if role0!='test'else q['seq'] for k,q in v.items())),streams=len(v),frames=sum(int(q['frames'])for q in v.values()),population=sum(int(q['events'])for q in a),old=sum(int(q['old'])for q in a),retained=sum(int(q['kept'])for q in a),max_KiB=max(int(q['kib'])for q in a)))
 write(tables/'data.csv',out)
if __name__=='__main__':
 if 'clock' in sys.argv:clock()
 ops();samples()
