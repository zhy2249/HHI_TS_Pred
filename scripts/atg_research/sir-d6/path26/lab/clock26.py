from ctc26 import *
from statistics import median
methods=['Current','567','Joint24',*frozen]
same=lambda n:n
def measure(only=False):
 check_executables()
 exe=work24/'ready/Joint24/ReadJoint24'
 z,=[v for v in tab24('rom')if v['edition']=='R2'and v['label']=='Joint24']
 assert sha(exe)==z['app']and z['legacy']=='0'
 d={q['cid']:q for q in tab24('ready')if q['label']=='Joint24'}
 assert len(d)==44 and all(d[q['cid']]['stream']==q['stream']and d[q['cid']]['app']==z['app'] for q in tab24('ctc') if q['label']=='Joint24')
 decoders['Joint24']=exe;manifest['Joint24']=z['app']
 rows=take('ctc');assert len(rows)==1144 and len(methods)==7
 rec={(u['cid'],u['label']):u for u in rows}
 def lane(cfg,core):
  runs=[]
  for x in sorted((q for q in points if q['cfg']==cfg and selected(q)),key=lambda r:r['qp']):
   _,md=original(x)
   for cycle in range(8):
    order=list(range(7))if cycle==0 else [(cycle-1+j)%7 for j in (0,1,6,2,5,3,4)]
    if cfg=='RA':order.reverse()
    block=[]
    for j,k in enumerate(order):
     name=methods[k];code=same(name);stream=file0(x,code);reference=rec[x['cid'],code]
     assert sha(stream)==reference['stream']and int(reference['checked'])==len(md)
     lg=folder(x)/f't{cycle}_{name}.log';marker=lg.with_suffix('.json')
     meta=dict(cid=x['cid'],seq=x['seq'],cfg=x['cfg'],qp=x['qp'],frames=x['frames'],start=x['start'],label=name,curve=code,core=core,cycle=cycle,order=j,app=manifest[name],stream=reference['stream'])
     if marker.exists():
      u=json.loads(marker.read_text());assert all(u[a]==v for a,v in meta.items())
      assert all(u[a]==v for a,v in verifylog(lg,md,code).items())
     else:
      assert not only
      times=run_log(['taskset','-c',str(core),decoders[name],'-b',stream,'--SEIDecodedPictureHash=1'],root,lg)
      u=dict(**meta,**times,**verifylog(lg,md,code));put(marker,json.dumps(u))
     block.append(u)
    if not only:print(x['case'],cycle,*[r['label']+'='+str(round(r['cpu'],3))for r in block],flush=True)
    runs+=block
  return runs
 with cf.ThreadPoolExecutor(2)as pool:
  jobs=[pool.submit(lane,cfg,core) for cfg,core in [('LB',2),('RA',6)]]
  data=sum([j.result()for j in jobs],[])
 assert len(data)==336 and sum(int(r['checked'])for r in data)==10920
 if only:assert take('times')==[{k:str(w)for k,w in v.items()}for v in data]
 else:export('times',data)
if __name__=='__main__':measure('verify'in sys.argv)
