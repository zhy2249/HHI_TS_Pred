from five import *
def run(tag):
 z=take(tag);tasks=[]
 ids={x['i']for x in z}
 assert len(ids)==25
 for (key,i),vs in by(z,lambda v:(v['name'],v['i'])).items():
  a=co[i];assert a['part']=='select';den=100./int(a['bits'])
  r={k:a[k]for k in ('i','seq','cfg','qp')};r['name']=key
  totals=lambda q:sum(float(v[q])for v in vs)
  g,h=totals('g'),totals('h')
  r.update(extra=den*totals('saved'),g=g*den/.69314718056,h=h*den/.69314718056)
  r.update({'role'+str(t):sum(float(v['saved'])for v in vs if int(v['task'])==t)*den for t in range(48)})
  tasks.append(r)
 export(tag+'_points',tasks);cols=['extra','g','h']+['role'+str(t)for t in range(48)]
 means=report(tasks,cols,['name']);export(tag+'_estimate',means)
 for key,v in by(means,lambda r:r['name']).items():
  if key.startswith('field'):continue
  print(key,*[f"{r['cfg']} {r['extra']:+.5f}/{r['g']/max(.0001,r['h']):.2f}" for r in v])
 for cfg in ('LB','RA'):
  print(cfg,[(s['name'],round(s['extra'],5))for s in sorted([r for r in means if r['name'].startswith('field')and r['cfg']==cfg],key=lambda z:-z['extra'])[:5]])
if __name__=='__main__':run(sys.argv[1])
