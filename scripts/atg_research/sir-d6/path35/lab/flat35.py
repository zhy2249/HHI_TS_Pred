from thirtyfive import *
from statistics import median
from charge21 import source
from ctc30 import decoders,run_log,cf
from check35 import exe
from build34 import exe as previous
from pilot33 import order as arrange
cand=['Line35','Flat','Eager','Split','Front']
labels=['Radius34',*cand]
ids=['30','62','35','66']
def measure(only=False):

 assert len(tab35('native_select'))==48
 fresh={(z['i'],z['label']):z for z in tab35('native_select')}
 def lane(cfg,core):
  data=[]
  for i in ids:
   a=co[i];n=i.zfill(3);logs=work35/'select'/n;reference=source[a['source']]
   if a['cfg']!=cfg:continue
   assert a['part']=='select'
   modes={}
   for name in labels:
    first='Line35' if name in ('Flat','Eager','Split','Front')else name
    f=logs/(first+'.bin');r=fresh[i,first]
    app=exe(name) if name in cand else previous('Radius34') if name=='Radius34' else decoders[name]
    assert sha(f)==r['stream'];digest=sha(app)
    if name in cand and name==first:assert digest==r['program']
    if name not in cand:assert digest==next(a['decoder']for a in tab34('catalog')if a['label']==name)
    modes[name]=(f,r,app,digest)
   for cycle in range(7):
    order=labels if cycle==0 else [labels[(cycle-1+x)%6] for x in arrange(6)]
    if cfg=='RA':order=list(reversed(order))
    for j,name in enumerate(order):
     f,r,app,digest=modes[name]
     lg=logs/f'flat{cycle}_{name}.log';marker=lg.with_suffix('.json')
     meta=dict(i=i,cfg=cfg,seq=a['seq'],qp=a['qp'],frames=a['frames'],core=core,label=name,cycle=cycle,order=j,stream=r['stream'],app=digest)
     if marker.exists():
      rec=json.loads(marker.read_text());assert all(rec[k]==v for k,v in meta.items())and rec['log']==sha(lg)
     else:
      assert not only
      stats=run_log(['taskset','-c',str(core),app,'-b',f,'--SEIDecodedPictureHash=1'],root,lg)
      rec=dict(**meta,**stats,log=sha(lg))
     txt=lg.read_text();v=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt);assert v==reference['md5']and len(v)==int(a['frames'])
     if name in cand:assert 'mode='+('Line35'if name in ('Flat','Eager','Split','Front')else name) in txt and 'SIR-D6-35'in txt
     rec.update(checked=len(v));data.append(rec)
     if not marker.exists():put(marker,json.dumps(rec))
    print(i,cycle,' '.join(r['label']+'='+str(round(r['cpu'],3))for r in data[-6:]),flush=True)
  return data
 with cf.ThreadPoolExecutor(2)as pool:
  futures=[pool.submit(lane,c,k)for c,k in [('LB',2),('RA',6)]]
  result=sum([j.result()for j in futures],[])
 assert len(result)==168
 if not only:save35('flat_time',result)
 else:assert tab35('flat_time')==[{k:str(v)for k,v in z.items()}for z in result]
def report35(save=True):
 a=tab35('flat_time');assert len(a)==168 and all(r['frames']==r['checked']for r in a)
 pts=[];roll=[]
 for i in ids:
  p=by([r for r in a if r['i']==i and int(r['cycle'])],lambda r:r['label'])
  for label in labels:
   assert sorted(int(q['order'])for q in p[label])==list(range(6))
   t=lambda x:median(float(q['cpu'])for q in p[x])
   info={k:p[label][0][k]for k in ('i','cfg','seq','qp','frames')}
   pts.append(dict(**info,label=label,seconds=t(label),vsLine=100*t(label)/t('Line35'),vsRadius=100*t(label)/t('Radius34'),pair=sum(float(q['cpu'])<float(v['cpu'])for q,v in zip(p[label],p['Radius34']))))
 for cfg in ('LB','RA','all'):
  for label in labels:
   r=[v for v in pts if cfg in ('all',v['cfg'])and v['label']==label]
   roll.append(dict(cfg=cfg,label=label,n=len(r),vsLine=mean(q['vsLine']for q in r),vsRadius=mean(q['vsRadius']for q in r),pair=sum(v['pair']for v in r)))
 for k,v in [('flat_points',pts),('flat_roll',roll)]:
  if save:save35(k,v)
  else:assert tab35(k)==[{k:str(v)for k,v in x.items()}for x in v]
 return roll
if __name__=='__main__':
 measure('check'in sys.argv)
 for r in report35('check'not in sys.argv):
  print(r['cfg'],r['label'],round(r['vsLine'],4),round(r['vsRadius'],4),r['pair'])
