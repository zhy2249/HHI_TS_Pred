from panel35 import *
def six(only=False):
 manifest(False)
 rows=tab35('ctc');lookup={(x['cid'],x['label']):x for x in rows}
 assert len(lookup)==len(rows)==264
 def lane(cfg,core):
  out=[]
  for x in sorted((q for q in points if q['cfg']==cfg and selected(q)),key=lambda r:-int(r['qp'])):
   _,truth=validate(x)
   for lap in range(7):
    which=sequence if not lap else [sequence[(lap-1+k)%6] for k in order(6)]
    if cfg=='LB':which=which[::-1]
    block=[]
    for j,n in enumerate(which):
     r=lookup[x['cid'],n];f=stream(x,n)
     assert r['stream']==sha(f) and r['decoder']==apps[n] and r['frames']==r['checked']
     lg=zone(x)/f'back{lap}_{n}.log';mark=lg.with_suffix('.json')
     meta=dict(cid=x['cid'],seq=x['seq'],cfg=cfg,qp=x['qp'],start=x['start'],frames=x['frames'],core=core,label=n,cycle=lap,order=j,stream=r['stream'],app=apps[n])
     if not mark.exists():
      assert not only
      tm=run_log(['taskset','-c',str(core),bins[n],'-b',f,'--SEIDecodedPictureHash=1'],root,lg)
      a=dict(**meta,**tm,**checklog(lg,truth,n));put(mark,json.dumps(a))
     a=json.loads(mark.read_text())
     assert all(a[k]==v for k,v in meta.items())and all(a[k]==v for k,v in checklog(lg,truth,n).items())
     block.append(a)
    if not only:print(x['case'],lap,*[q['label']+'='+str(round(q['cpu'],4))for q in block],flush=True)
    out+=block
  return out
 with cf.ThreadPoolExecutor(2)as pool:
  jobs=[pool.submit(lane,c,t)for c,t in [('LB',2),('RA',6)]]
  v=sum([j.result()for j in jobs],[])
 assert len(v)==252 and sum(int(q['checked'])for q in v)==8190
 if not only:save35('reversed',v)
 assert tab35('reversed')==[{a:str(b)for a,b in r.items()}for r in v]
 print('timed',len(v),sum(int(q['checked'])for q in v))
if __name__=='__main__':six('verify'in sys.argv)
