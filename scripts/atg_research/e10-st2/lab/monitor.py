from core import *
base=root/'tests/clock';elapsed=time.time()
times={r['case']:float(r['cpu']) for r in rows(root.parent/'e10-st1/tables/decoded.csv')if r['method']=='Current'}
loads={i:0. for i in (2,4,6,8)};assigned={}
for k in sorted(times,key=times.get,reverse=True):
 a=min(loads,key=loads.get);assigned[k]=a;loads[a]+=times[k]
parts=cc.defaultdict(list)
for k,core in assigned.items():
 n=sum(1 for _ in (base/k).glob('*.ok'))
 parts[core].append((k,n))
print('count',sum(n for v in parts.values() for k,n in v))
for cpu,v in parts.items():
 sec=sum((250-n)*times[k]for k,n in v)
 print(cpu,sum(n for k,n in v),round(sec,1),next((k for k,n in v if 0<n<250),''))
for cfg in ['LB','RA']:
 finished=[k for k in times if k.startswith(cfg)and(base/k/'all.csv').is_file()]
 r=[]
 for k in finished:
  part=rows(base/k/'all.csv')
  assert len(part)==250
  ts=lambda n:stats.median(float(x['cpu'])for x in part if x['model']==n and x['kind'].startswith('full'))
  r.append({n:ts(n)for n in ['Current','H','S','P','F','HSPF','SPF','HPF','HSF','HSP']})
 if len(r)==8 or 'partial'in sys.argv and r:
  a={n:sum(q[n]for q in r)for n in r[0]}
  print(cfg,len(r),[f"{n} {100*dur/a['Current']:.2f}"for n,dur in a.items()])
live=Path('/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice/st2-measures.service')
if live.exists():
 for f in ('memory.current','memory.peak','memory.swap.peak','memory.events'):
  try:print(f, (live/f).read_text().strip().replace('\n',' '))
  except OSError:pass
