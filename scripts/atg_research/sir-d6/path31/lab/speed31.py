from thirtyone import *
from statistics import median
from charge21 import source
from ctc29 import decoders,run_log,cf
from check31 import exe
cand=['Tiny31','Pair31','Quad31']
labels=['Current','567','Lean29',*cand]
ids=['30','62','35','66']
def measure(only=False):
 assert len(tab31('select_actual'))==100
 old={(z['i'],z['label']):z for z in tab29('pre')}
 current={(z['i'],z['model']):z for z in tab28('raw_check')}
 fresh={(z['i'],z['label']):z for z in tab31('select_actual')}
 def lane(cfg,core):
  data=[]
  for i in ids:
   a=co[i];n=i.zfill(3);logs=work31/'select'/n;reference=source[a['source']]
   if a['cfg']!=cfg:continue
   assert a['part']=='select'
   modes={}
   for name in labels:
    if name in ('567','Current'):
     f=work28/'rawdev'/n/(name+'.bin');r=current[i,name];app=decoders[name]
    elif name=='Lean29':
     f=work29/'dev'/n/(name+'.bin');r=old[i,name];app=decoders[name]
    else:
     f=work31/'select'/n/(name+'.bin');r=fresh[i,name];app=exe(name)
    assert sha(f)==r['stream'];digest=sha(app)
    if 'app'in r:assert digest==r['app']
    if 'reader'in r:assert digest==r['reader']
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
     if name in cand:assert 'mode='+name in txt and 'SIR-D6-31'in txt
     rec.update(checked=len(v));data.append(rec)
     if not marker.exists():put(marker,json.dumps(rec))
    print(i,cycle,' '.join(r['label']+'='+str(round(r['cpu'],3))for r in data[-6:]),flush=True)
  return data
 with cf.ThreadPoolExecutor(2)as pool:
  futures=[pool.submit(lane,c,k)for c,k in [('LB',2),('RA',6)]]
  result=sum([j.result()for j in futures],[])
 assert len(result)==168
 if not only:save31('pilot_time',result)
 else:assert tab31('pilot_time')==[{k:str(v)for k,v in z.items()}for z in result]
def report31(save=True):
 a=tab31('pilot_time');assert len(a)==168 and all(r['frames']==r['checked']for r in a)
 pts=[];roll=[]
 for i in ids:
  p=by([r for r in a if r['i']==i and int(r['cycle'])],lambda r:r['label'])
  for label in labels:
   assert sorted(int(q['order'])for q in p[label])==list(range(6))
   t=lambda x:median(float(q['cpu'])for q in p[x])
   info={k:p[label][0][k]for k in ('i','cfg','seq','qp','frames')}
   pts.append(dict(**info,label=label,seconds=t(label),time=100*t(label)/t('Current'),vs567=100*t(label)/t('567'),vsLean=100*t(label)/t('Lean29'),pair=sum(float(q['cpu'])<float(v['cpu'])for q,v in zip(p[label],p['Lean29']))))
 for cfg in ('LB','RA','all'):
  for label in labels:
   r=[v for v in pts if cfg in ('all',v['cfg'])and v['label']==label]
   roll.append(dict(cfg=cfg,label=label,n=len(r),time=mean(q['time']for q in r),vs567=mean(q['vs567']for q in r),vsLean=mean(q['vsLean']for q in r),pair=sum(v['pair']for v in r)))
 for k,v in [('pilot_points',pts),('pilot_roll',roll)]:
  if save:save31(k,v)
  else:assert tab31(k)==[{k:str(v)for k,v in x.items()}for x in v]
 return roll
if __name__=='__main__':
 measure('check'in sys.argv)
 for r in report31('check'not in sys.argv):
  print(r['cfg'],r['label'],round(r['time'],4),round(r['vsLean'],4),r['pair'])
