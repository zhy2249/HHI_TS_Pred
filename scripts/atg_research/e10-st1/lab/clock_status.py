from core import *
d0=root/'tests/clock'
print('completed',sum(1 for f in d0.rglob('*.ok')),'/',1600)
for cfg in ['LB','RA']:
 g=cc.defaultdict(list)
 for f in d0.glob(cfg+'*/**/*.ok'):
  r=rd(f);x=r['id']
  if int(x['round'])>0:g[(x['case'],x['method'])].append(float(r['usage']['cpu']))
 if len(g)!=160 or not all(len(v)==4 for v in g.values()):continue
 def seconds(n):return sum(stats.median(t)for (k,a),t in g.items()if n==a)
 print(cfg,' '.join('%s %.2f'%(n,100*seconds(n)/seconds('Current'))for n in sorted(set(a for k,a in g))))
