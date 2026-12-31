from ctc24 import *
import ctc24,inspect
def check_executables():
 ctc24.check_executables()
 src=[lab24/name for name in ('link24.hpp','joined24.hpp','readout24.cpp','joined24.cpp','unify24.py','mapped24.hpp','unit24.hpp','united24.py')]
 src+=[pub24/'frozen.json',pub24/'matrix24.json',tb24/'rom.csv',tb24/'ctc.csv',tb24/'arithmetic.csv']
 for k in frozen:
  a,b=[next(q for q in tab24('rom')if q['edition']==v and q['label']==k)for v in ('R1','R2')]
  assert manifest[k]==a['app']and a['legacy']=='388'and b['main']=='196'and b['legacy']=='0'
  exe=work24/'ready'/k/('Read'+k);assert sha(exe)==b['app']
  decoders[k]=exe;manifest[k]=b['app']
 data=dict(identity='SIR-D6-24-R2',edition='Exact function substitution only for the dedicated sign slots. Same signal, parameters, syntax and streams as R1. No retraining or selection.',apps=manifest,files={str(p.relative_to(root)):sha(p)for p in src})
 file=pub24/'readers.json'
 if file.is_file():assert json.loads(file.read_text())==data
 else:put(file,json.dumps(data,indent=2)+'\n')
def review(verify=False):
 check_executables()
 old={(v['cid'],v['label']):v for v in tab24('ctc')}
 def lane(index):
  rows=[]
  for x in points[index::2]:
   for k in frozen:
    src=old[x['cid'],k]
    if verify:assert (folder(x)/('ready_'+k+'.json')).is_file()
    v=decode(x,src,'ready',core=2+4*index)
    assert v['app']==manifest[k] and v['stream']==src['stream']and v['checked']==int(x['frames'])
    log=folder(x)/('ready_'+k+'.log');assert 'SIR-D6-24-R2' in log.read_text()
    rows.append(dict(cfg=x['cfg'],seq=x['seq'],start=x['start'],qp=x['qp'],frames=x['frames'],**v))
   if not verify:print('ready',x['case'],flush=True)
  return rows
 with cf.ThreadPoolExecutor(2)as pool:data=sum(pool.map(lane,[0,1]),[])
 assert len(data)==176 and sum(int(r['checked'])for r in data)==5696
 if verify:assert tab24('ready')==[{k:str(z)for k,z in r.items()}for r in data]
 else:
  save24('ready',data)
  import proof24
  env=vars(proof24).copy()
  env['decoders']=decoders
  env['export']=lambda name,rows:save24('ready_negative',rows)
  exec(inspect.getsource(proof24.bad),env);env['bad']()
  print('same streams revalidated',len(data))
if __name__=='__main__':review('verify'in sys.argv)
