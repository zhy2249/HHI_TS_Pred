from analysis_ma import *
from clock_ma import organise,select,major,programs,basefile,tag
def process():
 rr=read('timing')
 plan0=organise()
 assert len(rr)==4608 and sum(int(t['verified'])for t in rr)==149760
 v=ix(rr,'case','order')
 assert len(v)==len(rr)
 lookup=ix(read('points'),'case','run')
 ss={f:sha(f)for f in set(programs.values())}
 per=[];jit=[]
 for k,(core,order)in plan0.items():
  group=cc.defaultdict(list)
  labels={}
  for j,(g,x,rd0)in enumerate(order):
   z=v[k,str(j)];name=select(g,x)
   assert z['round']==rd0 and z['method']==name and int(z['core'])==core and z['status']=='0'
   assert ss[programs[g,x]]==z['binary']and int(z['verified'])==int(cat[k]['frames'])
   assert z['stream']==(lookup[k,name]['stream'] if g>0 else cat[k]['source'])
   if rd0=='warm':continue
   if name=='Current':labels[rd0]=float(z['cpu'])
   if name!='Current'or rd0.startswith('R'):group[name].append(z)
  t=[x for name,x in labels.items()if name.startswith('Q')]
  assert len(t)==16
  v0=stats.median(t)
  jit.append(dict(cfg=cat[k]['config'],case=k,median_cpu=v0,normalized_mad=100*stats.median(abs(h/v0-1)for h in t),p10_pct=100*stats.quantiles(t,n=10,method='inclusive')[0]/v0,p90_pct=100*stats.quantiles(t,n=10,method='inclusive')[-1]/v0))
  for n,ar in group.items():
   x=ar[0];g=int(x['group']);i=int(x['id']);t=[float(q['cpu'])for q in ar]
   assert len(t)==(4 if (g,i) in major or g==0 else 2 if g<0 else 1)
   par=stats.median(float(q['cpu'])for q in group['Current']) if len(t)>1 else labels[x['round']]
   full=stats.median(float(q['cpu'])for q in group[label(g,0)]) if g>0 else par
   per.append(dict(cfg=x['cfg'],case=k,seq=x['seq'],qp=x['qp'],core=core,group=g,id=i,method=n,rounds=len(t),cpu=stats.median(t),ref_cpu=par,A8_cpu=full,ratio_pct=100*stats.median(t)/par,vs_A8_pct=100*stats.median(t)/full,low_s=min(t),high_s=max(t),peak_kib=max(int(q['kib'])for q in ar)))
 assert len(per)==16*179
 t0=[]
 for cfg in ('LB','RA'):
  for n in dict.fromkeys(z['method'] for z in per):
   a=[q for q in per if q['cfg']==cfg and q['method']==n]
   assert len(a)==8
   def value(lst,base='ref_cpu'):return 100*sum(q['cpu'] for q in lst)/sum(q[base]for q in lst)
   worst=max(a,key=lambda r:r['ratio_pct'])
   rds=[]
   if a[0]['rounds']==4:
    for j in ['R1','R2','R3','R4']:
     z=[q for q in rr if q['cfg']==cfg and q['round']==j]
     def wt(lbl):return sum(float(q['cpu'])for q in z if q['method']==lbl)
     rds.append(100*wt(n)/wt('Current'))
   t0.append(dict(cfg=cfg,method=n,rounds=a[0]['rounds'],cpu=sum(t['cpu']for t in a),ref_cpu=sum(t['ref_cpu']for t in a),ratio_pct=value(a),vs_A8_pct=value(a,'A8_cpu'),C_pct=value([r for r in a if r['seq']=='BQMall']),E_pct=value([r for r in a if r['seq']=='Johnny']),worst=worst['case'],worst_pct=worst['ratio_pct'],low_round_pct=min(rds) if rds else '',high_round_pct=max(rds) if rds else '',peak_kib=max(t['peak_kib'] for t in a)))
 write(tables/'clock_points.csv',per);write(tables/'clock_summary.csv',t0);write(tables/'clock_jitter.csv',jit)
 log('timing',len(t0),len(per),len(jit))
if __name__=='__main__':process();summary(True)
