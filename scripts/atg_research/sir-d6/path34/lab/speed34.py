from thirtyfour import *
from statistics import median
from charge21 import source
from ctc30 import decoders,run_log,cf
from check34 import exe
from build33 import app as prior33
from lock34 import lock
cand=['Refit34','Radius34','Offset34']
labels=['Current','567','Slim30',*cand]
ids=['30','62','35','66']
def measure(only=False):
 lock(True)
 assert len(tab34('native_select'))==48
 fresh={(z['i'],z['label']):z for z in tab34('native_select')}
 def lane(cfg,core):
  data=[]
  for i in ids:
   a=co[i];n=i.zfill(3);logs=work34/'select'/n;reference=source[a['source']]
   if a['cfg']!=cfg:continue
   assert a['part']=='select'
   modes={}
   for name in labels:
    f=logs/(name+'.bin');r=fresh[i,name]
    app=exe(name) if name in cand else prior33('Slim30','Small') if name=='Slim30' else decoders[name]
    assert sha(f)==r['stream'];digest=sha(app)
    if name in cand:assert digest==r['program']
    else:assert digest==next(a['program']for a in tab33('catalog')if a['label']==('SmallSlim30'if name=='Slim30'else name))
    modes[name]=(f,r,app,digest)
   for cycle in range(7):
    order=labels if cycle==0 else [labels[(cycle-1+x)%6] for x in [0,1,5,2,4,3]]
    if cfg=='RA':order=list(reversed(order))
    for j,name in enumerate(order):
     f,r,app,digest=modes[name]
     lg=logs/f's{cycle}_{name}.log';marker=lg.with_suffix('.json')
     meta=dict(i=i,cfg=cfg,seq=a['seq'],qp=a['qp'],frames=a['frames'],core=core,label=name,cycle=cycle,order=j,stream=r['stream'],app=digest)
     if marker.exists():
      rec=json.loads(marker.read_text());assert all(rec[k]==v for k,v in meta.items())and rec['log']==sha(lg)
     else:
      assert not only
      stats=run_log(['taskset','-c',str(core),app,'-b',f,'--SEIDecodedPictureHash=1'],root,lg)
      rec=dict(**meta,**stats,log=sha(lg))
     txt=lg.read_text();v=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt);assert v==reference['md5']and len(v)==int(a['frames'])
     if name in cand:assert 'mode='+name in txt and 'SIR-D6-34'in txt
     rec.update(checked=len(v));data.append(rec)
     if not marker.exists():put(marker,json.dumps(rec))
    print(i,cycle,' '.join(r['label']+'='+str(round(r['cpu'],3))for r in data[-6:]),flush=True)
  return data
 with cf.ThreadPoolExecutor(2)as pool:
  futures=[pool.submit(lane,c,k)for c,k in [('LB',2),('RA',6)]]
  result=sum([j.result()for j in futures],[])
 assert len(result)==168
 if not only:save34('pilot_time',result)
 else:assert tab34('pilot_time')==[{k:str(v)for k,v in z.items()}for z in result]
def report34(save=True):
 a=tab34('pilot_time');assert len(a)==168 and all(r['frames']==r['checked']for r in a)
 pts=[];roll=[]
 for i in ids:
  p=by([r for r in a if r['i']==i and int(r['cycle'])],lambda r:r['label'])
  for label in labels:
   assert sorted(int(q['order'])for q in p[label])==list(range(6))
   t=lambda x:median(float(q['cpu'])for q in p[x])
   info={k:p[label][0][k]for k in ('i','cfg','seq','qp','frames')}
   pts.append(dict(**info,label=label,seconds=t(label),time=100*t(label)/t('Current'),vs567=100*t(label)/t('567'),vsSlim=100*t(label)/t('Slim30'),pair=sum(float(q['cpu'])<float(v['cpu'])for q,v in zip(p[label],p['Slim30']))))
 for cfg in ('LB','RA','all'):
  for label in labels:
   r=[v for v in pts if cfg in ('all',v['cfg'])and v['label']==label]
   roll.append(dict(cfg=cfg,label=label,n=len(r),time=mean(q['time']for q in r),vs567=mean(q['vs567']for q in r),vsSlim=mean(q['vsSlim']for q in r),pair=sum(v['pair']for v in r)))
 for k,v in [('pilot_points',pts),('pilot_roll',roll)]:
  if save:save34(k,v)
  else:assert tab34(k)==[{k:str(v)for k,v in x.items()}for x in v]
 return roll
if __name__=='__main__':
 measure('check'in sys.argv)
 for r in report34('check'not in sys.argv):
  print(r['cfg'],r['label'],round(r['time'],4),round(r['vsSlim'],4),r['pair'])
