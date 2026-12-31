from twentytwo import *
from statistics import median
import time,concurrent.futures
names=['Probe4','Probe7','Probe8','Probe9','Probe10','Probe5']
idx=['30','35','62','66']
cases={r['i']:r for r in tab21('precheck')if r['label']=='Split21'}
def active(k):return work21/'Read21Split21'if k=='Split21'else work22/k
def inputs(i):
 a=cases[i];assert co[i]['part']=='select'
 d=work21/'dev'/i.zfill(3)
 rows=work22/(i+'.rows');f=d/'Split21.bin';g=d/'Split21.log'
 assert a['stream']==sha(f)and a['log']==sha(g)
 ref,=[x for x in tab22('reference')if x['i']==i]
 assert a['digest']==ref['digest']and rows.stat().st_size==int(ref['events'])*2
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',g.read_text());assert len(md)==int(a['frames'])
 return rows,f,md,int(ref['events'])
def valid(lg,truth,key,n):
 text=lg.read_text(errors='replace')
 assert 'mode=Split21 identity=0xD699'in text and re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)==truth
 found=re.findall(r'D6-DIAGNOSTIC-ONLY L=(\d+) n=(\d+) mismatches=(\d+)',text)
 if key=='Split21':assert not found;return -1
 (lev,num,diff),=found;assert lev==key[5:]and int(num)==n
 assert (int(diff)==0)==(lev=='0')
 return int(diff)
def measure():
 reader={name:sha(active(name))for name in names}
 def stream(num,core):
  data=[]
  for ind in idx:
   a=cases[ind]
   if a['cfg']!=num:continue
   folder=work22/'layer'/ind;folder.mkdir(parents=True,exist_ok=True)
   rows,src,md,n=inputs(ind)
   for t in range(7):
    order=[(t-1+i)%6 for i in (0,1,5,2,4,3)] if t else list(range(6))
    if num=='RA':order.reverse()
    block=[]
    for j,k in enumerate(order):
     name=names[k]
     file=folder/(str(t)+'_'+name+'.log');receipt=file.with_suffix('.json')
     if receipt.is_file():
      row=json.loads(receipt.read_text())
      assert row['app']==reader[name]and row['stream']==a['stream']and row['core']==core and row['order']==j and row['log']==sha(file)
      assert valid(file,md,name,n)==row['diff']
     else:
      with file.open('w')as g, rows.open('rb')as guide:
       start=time.monotonic()
       p0=subprocess.Popen(['taskset','-c',str(core),str(active(name)),'-b',str(src),'--SEIDecodedPictureHash=1'],cwd=root,stdout=g,stderr=g,stdin=guide)
       pid,st,r=os.wait4(p0.pid,0);p0.returncode=os.waitstatus_to_exitcode(st);wall=time.monotonic()-start
       assert p0.returncode==0,(file,p0.returncode)
       g.flush();os.fsync(g.fileno())
      errors=valid(file,md,name,n)
      row=dict(i=ind,seq=a['seq'],cfg=num,qp=a['qp'],frames=len(md),n=n,core=core,label=name,cycle=t,order=j,diff=errors,cpu=r.ru_utime+r.ru_stime,wall=wall,kib=r.ru_maxrss,stream=a['stream'],app=reader[name],log=sha(file))
      put(receipt,json.dumps(row))
     block.append(row)
    data+=block
    print(ind,t,*(r['label']+'='+str(round(r['cpu'],3))for r in block),flush=True)
  return data
 with concurrent.futures.ThreadPoolExecutor(2)as pool:
  jobs=[pool.submit(stream,'LB',2),pool.submit(stream,'RA',6)]
  result=sum([job.result()for job in jobs],[])
 save22('layer',result)
def summary(save=True):
 raw=tab22('layer')
 out=[]
 assert len(raw)==168 and sum(int(q['frames'])for q in raw)==4116
 for i,v in by(raw,lambda u:u['i']).items():
  lanes=by([r for r in v if int(r['cycle'])!=0],lambda u:u['label'])
  assert len(lanes)==6 and len(v)==42
  x={n:[float(j['cpu'])for j in sorted(lanes[n],key=lambda r:int(r['cycle']))]for n in names}
  for j,n in enumerate(names):
   a=lanes[n];r=a[0]
   assert sorted(int(q['order'])for q in a)==list(range(6))
   assert len({q['diff']for q in a})==len({q['app']for q in a})==1
   prev=names[j-1] if j else n
   m=x[prev];z=x[n]
   rel=lambda s:100*median(z)/median(x[s])
   ns=lambda a,b:(median(a)-median(b))*1e9/int(r['n'])
   delta=[ns(m[:l]+m[l+1:],z[:l]+z[l+1:])for l in range(6)]
   out.append(dict(i=i,seq=r['seq'],cfg=r['cfg'],qp=r['qp'],label=n,prev=prev,n=r['n'],mismatch=r['diff'],cpu=median(z),native=rel('Probe5'),common=rel('Probe4'),relative=rel(prev),saved=ns(m,z),lo=min(delta),hi=max(delta),faster=sum(u>v for u,v in zip(m,z))))
 agg=[]
 for name in names:
  for cfg in ('LB','RA','all'):
   a=[v for v in out if v['label']==name and cfg in (v['cfg'],'all')]
   rec=dict(label=name,cfg=cfg,prev=a[0]['prev'],points=len(a),**{k:mean(v[k]for v in a)for k in ['native','common','relative','saved','lo','hi']},faster=sum(v['faster']for v in a))
   agg.append(rec)
   if cfg=='all':print(name,*[round(rec[k],4)for k in ('common','saved','lo','hi','faster')])
 for tag,z in [('layer_points',out),('layer_summary',agg)]:
  if save:save22(tag,z)
  else:assert tab22(tag)==[{k:str(w)for k,w in v.items()}for v in z]
 return agg
if __name__=='__main__':
 if 'test' in sys.argv:measure()
 summary()
