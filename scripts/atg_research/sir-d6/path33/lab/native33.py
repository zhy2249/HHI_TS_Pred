from freeze33 import *
from ctc30 import points,selected,original,file0,decoders,run_log,verifylog,cf,count
from pilot33 import order
rec={(r['cid'],r['label']):r for r in tab30('ctc')if r['label']in parents}
bins={k:decoders[k] if k in parents else app(base33(k),'Small')for k in phases}
sign={k:sha(v)for k,v in bins.items()}
def verify33():
 assert lock33(True)=='5de4e0dd1d8e1ba963c370aa80b212a4730981b69e65e564d68f52528a90eed4'
 assert len(rec)==44*5 and len(points)==44 and len(phases)==8 and sum(selected(u) for u in points)==6
 for x in points:
  _,md=original(x)
  for k in parents:
   r=rec[x['cid'],k];s=file0(x,k)
   assert sha(s)==r['stream'] and count(s.read_bytes())==int(r['bits']) and sign[k]==r['decoder']and len(md)==int(r['checked'])
def one(x,n,md,core,cycle,j,only=False):
 k=base33(n);path=file0(x,k);v=rec[x['cid'],k]
 assert sha(path)==v['stream']
 f=work33/('native'if cycle<0 else 'timing')/x['cid'].zfill(3);f.mkdir(exist_ok=True,parents=True)
 lg=f/f'{cycle}_{n}.log';mark=lg.with_suffix('.json')
 meta=dict(cid=x['cid'],seq=x['seq'],cfg=x['cfg'],qp=x['qp'],frames=x['frames'],start=x['start'],label=n,curve=k,core=core,cycle=cycle,order=j,app=sign[n],stream=v['stream'])
 if mark.exists():
  r=json.loads(mark.read_text())
  assert all(r[a]==b for a,b in meta.items()) and all(r[a]==b for a,b in verifylog(lg,md,k).items())
 else:
  assert not only
  tm=run_log(['taskset','-c',str(core),bins[n],'-b',path,'--SEIDecodedPictureHash=1'],root,lg)
  r=dict(**meta,**tm,**verifylog(lg,md,k));put(mark,json.dumps(r))
 return r
def jobs33(clock=False,only=False):
 verify33()
 def lane(n):
  out=[];cfg=['LB','RA'][n];core=2+4*n
  cases=sorted([x for x in points if x['cfg']==cfg and selected(x)],key=lambda x:x['qp']) if clock else points[n::2]
  for x in cases:
   _,md=original(x)
   for t in range(9) if clock else [-1]:
    a=phases if t==0 else [phases[(t-1+j)%8]for j in order(8)]if t>0 else ['Small'+l for l in names]
    if n==1:a=a[::-1]
    row=[one(x,y,md,core,t,j,only)for j,y in enumerate(a)]
    if not only:print(x['case'],t,*[q['label']+'='+str(round(q['cpu'],4))for q in row],flush=True)
    out.extend(row)
  return out
 with cf.ThreadPoolExecutor(2) as pool:out=sum(pool.map(lane,[0,1]),[])
 key='timing'if clock else 'native'
 assert len(out)==(432 if clock else 132)
 if not only:save33(key,out)
 assert tab33(key)==[{a:str(b)for a,b in z.items()}for z in out]
 print(key,len(out),sum(x['checked']for x in out),flush=True)
if __name__=='__main__':jobs33('clock'in sys.argv,'verify'in sys.argv)
