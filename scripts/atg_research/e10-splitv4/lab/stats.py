from scope import *
from measure import prog
allmodes=[0,-1,-2,-3,-4]+modes
def clock():
 plan=read('schedule');raw=read('timings')
 assert len(plan)==len(raw)==4848
 table=ix(raw,'case','ord');refs=ix(read('points'),'case','mode')
 binaries={i:sha(prog(i))for i in [0,-1,-2,-3,-4,1]}
 by=cc.defaultdict(list)
 for p0 in plan:
  k=p0['case'];v=table[k,p0['ord']];i=int(v['mode'])
  assert all(p0[t]==v[t]for t in p0)
  assert v['verified']==cat[k]['frames']and v['status']=='0'
  assert v['binary']==binaries[min(i,1)]and v['stream']==refs[k,str(227 if i==-4 else 127 if i==-3 else max(i,0))]['stream']
  if v['round']!='W':by[k,i].append(v)
 def med(k,i,j=0):
  return stats.median(float(v['cpu'])for v in by[k,i]if not j or v['round']==str(j))
 def total(keys,i,j=0):return sum(med(k,i,j)for k in keys)
 def rat(keys,i,base=0,j=0):return 100*total(keys,i,j)/total(keys,base,j)
 ar=[];detail=[];reps=[];jitter=[];pair=[]
 for c in cfgs:
  ks=[k for k in cat if cat[k]['config']==c];assert len(ks)==8
  ref=[float(v['cpu'])*100/med(k,0)for k in ks for v in by[k,0]]
  assert len(ref)==224
  qs=stats.quantiles(ref,n=10,method='inclusive')
  jitter.append(dict(cfg=c,repeats=len(ref),p10=qs[0],p50=qs[4],p90=qs[-1]))
  for i in allmodes:
   n=4 if i<=0 or important(i)else 2
   b=dict(cfg=c,mode=i,method=prof(i),rounds=n);part=[]
   for k in ks:
    samples=by[k,i]
    assert len(samples)==(28 if i==0 else n)
    assert len({q['core']for q in samples+by[k,0]})==1
    a=dict(**b,case=k,seq=cat[k]['sequence'],qp=cat[k]['qp'],core=samples[0]['core'],cpu=med(k,i),ref=med(k,0),ratio=rat([k],i),kib=max(int(z['kib'])for z in samples),**{f'R{j}':rat([k],i,j=j)if j<=n else'' for j in range(1,5)})
    part.append(a);detail.append(a)
   for j in range(1,n+1):
    reps.append(dict(**b,repeat=j,cpu=total(ks,i,j),ref=total(ks,0,j),ratio=rat(ks,i,j=j)))
   spread=[r['ratio']for r in reps[-n:]];peak=max(part,key=lambda t:t['ratio'])
   row=dict(**b,cpu=total(ks,i),ref=total(ks,0),ratio=rat(ks,i),vs_off=rat(ks,i,-2),vs_fallback=rat(ks,i,-1),low=min(spread),high=max(spread),peak=peak['ratio'],worst=peak['case'],kib=max(t['kib']for t in part),**{s:rat([k for k in ks if cat[k]['sequence']==s],i)for s in ('BQMall','Johnny')},**{f'Q{j}':rat([k for k in ks if int(cat[k]['qp'])==j],i)for j in (22,27,32,37)})
   ar.append(row)
   if i<1 or important(i):print(c,prof(i),*[round(row[t],2)for t in ('ratio','low','high','peak')])
  for q in read('increments'):
   if q['cfg']!=c:continue
   i=int(q['mode']);k=int(q['ref'])
   pair.append(dict(**q,cpu_delta=total(ks,i)-total(ks,k),vs_prior=rat(ks,i,k),cost_change_pp=rat(ks,i)-rat(ks,k)))
 for f,r in [('timing',ar),('clock_points',detail),('rounds',reps),('jitter',jitter),('increment_time',pair)]:write(tables/(f+'.csv'),r)

def neighbours():
 tm=ix(read('timing'),'cfg','method')
 by=cc.defaultdict(list)
 for r in read('timings'):
  if r['round']=='W':continue
  by[r['case'],r['round']].append(r)
 values=cc.defaultdict(list)
 for (k,j),group in by.items():
  ordered=sorted(group,key=lambda x:int(x['ord']))
  for x,r in enumerate(ordered):
   if r['mode']=='0':continue
   lo=next(v for v in reversed(ordered[:x]) if v['mode']=='0')
   hi=next(v for v in ordered[x+1:] if v['mode']=='0')
   values[r['method'],k].append(float(r['cpu'])*2/(float(lo['cpu'])+float(hi['cpu'])))
 out0=[]
 for (c,m),v in tm.items():
  if m=='Current':continue
  ref={q['case']:float(q['ref'])for q in read('clock_points') if q['cfg']==c and q['method']==m}
  ratio=100*sum(t*stats.median(values[m,k])for k,t in ref.items())/sum(ref.values())
  out0.append(dict(cfg=c,method=m,main_pct=v['ratio'],nearby_pct=ratio,difference_pp=ratio-float(v['ratio'])))
 write(tables/'nearby.csv',out0)

if __name__=='__main__':
 clock()
 neighbours()
