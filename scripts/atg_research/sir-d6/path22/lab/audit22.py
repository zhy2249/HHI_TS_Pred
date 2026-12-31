from twentytwo import *
from seal22 import freeze
import ctc21 as parent
import concurrent.futures as cf
labels=['Current','567','Split21','Reuse22','Fuse22']
shapes={n:n if n in labels[:3]else 'Split21'for n in labels}
drivers={n:parent.decoders[n]if n in labels[:3]else work22/n for n in labels}
records={(r['cid'],r['label']):r for r in tab21('ctc')}
def check():
 assert freeze()=='33230944fa5432e42257922f6b0ad9e5abdd90990b5225a0a9e97c48a02851f1'
 parent.check_executables()
 for n in labels[:3]:assert parent.manifest[n]==sha(drivers[n])
def one(job,app,x,name,core,pos,cycle,readonly=False):
 cid=x['cid'];mode=shapes[name]
 z=records[cid,mode];f=parent.file0(x,mode);_,md=parent.original(x)
 assert sha(f)==z['stream'] and int(z['bits'])==parent.count(f.read_bytes())
 w=work22/'audit'/cid.zfill(3);w.mkdir(exist_ok=True,parents=True)
 lg=w/f'{job}_{cycle}_{name}.log';rec=lg.with_suffix('.json')
 ident=dict(cid=cid,seq=x['seq'],cfg=x['cfg'],qp=x['qp'],start=x['start'],frames=x['frames'],label=name,job=job,cycle=cycle,order=pos,core=core,app=app[name],model=mode,stream=z['stream'],bits=z['bits'])
 if rec.is_file():
  row=json.loads(rec.read_text())
  assert all(row[k]==v for k,v in ident.items())
  assert all(row[k]==v for k,v in parent.verifylog(lg,md,mode).items())
 else:
  assert not readonly
  obs=parent.run_log(['taskset','-c',str(core),drivers[name],'-b',f,'--SEIDecodedPictureHash=1'],root,lg)
  row=dict(**ident,**obs,**parent.verifylog(lg,md,mode))
  put(rec,json.dumps(row))
 assert 'D6-DIAGNOSTIC-ONLY'not in lg.read_text(errors='replace')
 return row
def study(checkonly=False):
 check();app={n:sha(f)for n,f in drivers.items()}
 def lane(cfg,core,job):
  rows=[]
  for x in sorted((x for x in parent.points if cfg==x['cfg']and(job=='proof'or parent.selected(x))),key=lambda x:x['qp']):
   if job=='proof':
    rows.append(one(job,app,x,'Fuse22',core,0,0,checkonly))
    if not checkonly:print('matched',x['case'],flush=True)
   else:
    for k in range(11):
     rot=[(max(0,k-1)+j)%5 for j in (0,1,4,2,3)]
     if (k>5)!=(cfg=='RA'):rot.reverse()
     block=[one(job,app,x,labels[j],core,l,k,checkonly)for l,j in enumerate(rot)]
     rows+=block
     if not checkonly:print('time',x['case'],k,*[r['label']+'='+str(round(r['cpu'],3))for r in block],flush=True)
  return rows
 for job in ('proof','paired'):
  with cf.ThreadPoolExecutor(2)as pool:
   v=[pool.submit(lane,cfg,core,job)for cfg,core in [('LB',2),('RA',6)]]
   out=sum([h.result()for h in v],[])
  assert len(out)==(44 if job=='proof'else 330)and sum(z['checked']for z in out)==(1424 if job=='proof'else 10725)
  if checkonly:assert tab22(job)==[{k:str(v)for k,v in r.items()}for r in out]
  else:save22(job,out)
if __name__=='__main__':study('verify'in sys.argv)
