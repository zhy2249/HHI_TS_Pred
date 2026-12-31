from twentyfour import *
import concurrent.futures as cf
from statistics import median
import time
def timing():
 ex={'Pulse23':work23/'Pulse23/ReadPulse23','Exact24':work24/'ReadExact24'}
 sig={k:sha(x)for k,x in ex.items()}
 def run(cfg,core):
  rows=[]
  for c in tab23('pre'):
   if c['cfg']!=cfg or c['label']!='Pulse23':continue
   i=c['i'];p0=work23/'dev'/i.zfill(3);f=p0/'Pulse23.bin';t=p0/'Pulse23.log'
   assert sha(f)==c['stream']and sha(t)==c['log']and sig['Pulse23']==c['app']and co[i]['part']=='select'
   key=lambda path:re.findall(r'\[MD5:([\w,]+),\(OK\)\]',path.read_text(errors='replace'))
   truth=key(t);assert len(truth)==int(c['frames'])
   w=work24/'tape'/i;w.mkdir(exist_ok=True,parents=True)
   for cycle in range(7):
    order=list(ex)[::-1 if ((cycle%2)!=0)^(cfg=='RA')else 1]
    for j,k in enumerate(order):
     lg=w/f'{cycle}_{k}.log';receipt=lg.with_suffix('.json')
     identity=dict(i=i,cfg=cfg,seq=c['seq'],qp=c['qp'],frames=c['frames'],stream=c['stream'],app=sig[k],label=k,core=core,cycle=cycle,order=j)
     if receipt.is_file():
      r=json.loads(receipt.read_text())
      assert all(r[h]==v for h,v in identity.items())and sha(lg)==r['log']
     else:
      with lg.open('w')as a:
       start=time.monotonic()
       q=subprocess.Popen(['taskset','-c',str(core),str(ex[k]),'-b',str(f),'--SEIDecodedPictureHash=1'],cwd=root,stdout=a,stderr=a)
       _,st,z=os.wait4(q.pid,0);q.returncode=os.waitstatus_to_exitcode(st);wall=time.monotonic()-start
       a.flush();os.fsync(a.fileno());assert not q.returncode,(lg,q.returncode)
      r=dict(**identity,log=sha(lg),cpu=z.ru_utime+z.ru_stime,wall=wall,peak=z.ru_maxrss)
     assert key(lg)==truth and 'mode=Pulse23 identity=0xD6A1'in lg.read_text()
     if not receipt.exists():put(receipt,json.dumps(r))
     rows.append(r)
    print(cfg,i,cycle,*[round(a['cpu'],4)for a in rows[-2:]],flush=True)
  return rows
 with cf.ThreadPoolExecutor(2)as jobs:
  tasks=[jobs.submit(run,'LB',2),jobs.submit(run,'RA',6)];z=sum([j.result()for j in tasks],[])
 save24('exact_native',z)
def summarize(save=True):
 q=tab24('exact_native');assert len(q)==112 and sum(int(i['frames'])for i in q)==2744
 r=[]
 for i,v in by(q,lambda x:x['i']).items():
  u=by([x for x in v if x['cycle']!='0'],lambda r:r['label'])
  for k,x in u.items():assert len(x)==6 and sum(int(w['order'])for w in x)==3 and len(set(w['app']for w in x))==1
  a,b=[[float(t['cpu'])for t in u[n]]for n in ('Pulse23','Exact24')]
  x=100*median(b)/median(a)
  d=[100*median(b[:j]+b[j+1:])/median(a[:j]+a[j+1:])for j in range(6)]
  r.append(dict(i=i,seq=v[0]['seq'],cfg=v[0]['cfg'],qp=v[0]['qp'],old=median(a),new=median(b),ratio=x,fast=sum(k<j for k,j in zip(b,a)),low=min(d),high=max(d)))
 if save:save24('exact_native_summary',r)
 else:assert tab24('exact_native_summary')==[{k:str(v)for k,v in a.items()}for a in r]
 for cfg in ('LB','RA','all'):
  y=[t for t in r if cfg in ('all',t['cfg'])]
  print(cfg,mean(t['ratio']for t in y),sum(t['fast']for t in y))
if __name__=='__main__':timing();summarize()
