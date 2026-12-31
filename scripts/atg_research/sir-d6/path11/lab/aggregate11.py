from eleven import *
import numpy as np
def analyze(write=True):
 def save(k,z):
  if write:save11(k,z)
  else:assert tab11(k)==[{a:str(b) for a,b in r.items()}for r in z],k
 total=[]
 for part in ['train','select','check']:
  b=tab11('verified_'+part)
  for name,v in by(b,lambda r:r['label']).items():
   def s(k):return sum(int(r[k])for r in v)
   total.append(dict(part=part,label=name,streams=len(v),frames=s('frames'),events=s('n'),active=s('active'),path=s('paths'),published=s('batches'),selected=s('masked'),features=s('active')*16,clipped=s('clipped'),saturated=s('saturated'),peak=max(int(q['maximum']) for q in v)))
 save('sync',total)
 paths=[]
 for k in (0,1,3):
  r=tab11('group'+str(k)+'_score')
  for item in r:
   if int(item['id'])in (2,5,13,22,26,31,34):paths.append(item)
 save('ablation',paths)
 z=[]
 for q in ('select0','select1','low1'):
  for v in tab11(q+'_score'):z.append(dict(training=q,**v))
 save('route',z)
 cost=tab11('predict_score')
 best=sorted([x for x in cost if x['key']=='all'and float(x['lam'])==.5],key=lambda x:(x['cfg'],int(x['time'])))
 save('lag',best)
 if not (tb11/'traffic.csv').exists():return
 t=[]
 for keys,r in by(tab11('traffic'),lambda a:(a['sample'],a['cfg'],a['label'])).items():
  sample,cfg,label=keys
  num=lambda k:sum(int(x[k])for x in r)
  n=num('n');t.append(dict(sample=sample,cfg=cfg,label=label,n=n,active=num('active'),published=num('publishes'),per_bin=num('read')/n,publication=num('publishes')/n,changed=num('polar'),active_frac=num('active')/n))
 save('load',t)
 f=tab11('bd_summary');etc=[]
 for k in ['567','A4','Scale4','Scale8','Pulse4','Pulse8']:
  def at(g):return float(next(x['bd_611_pct']for x in f if x['label']==k and x['ref']=='Current' and x['scope']==g))
  a,c,e,b=map(at,['LB7','LBC','LBE','RAC']);assert abs(a-(4*c+3*e)/7)<1e-8
  etc.append(dict(label=k,lb=a,c=c,e=e,ra=b,common=b-c,mix=c-a,gap=b-a,left_lb=a+3,left_ra=b+3))
 save('split',etc)
def earlier():
 import low11,select11
 for n,t,j in [('Pulse8',select11,0),('Pulse4',low11,1)]:
  G,H=t.population(j)
  assert np.all(np.isfinite(H))and np.max(abs(H-H.swapaxes(1,2)))<1e-9
  with (work11/(n+'.npz')).open('wb')as f:np.savez_compressed(f,g=G,h=H);f.flush();os.fsync(f.fileno())
if __name__=='__main__':
 if 'earlier'in sys.argv:earlier()
 analyze()

