from panel import *
from functools import lru_cache
import resource
manifest=json.loads((dist/'matrix.json').read_text())
def check_executables():
 checkapp()
 for tag,exe in dict(**decoders,reader=observer,align=align,writer=wk/'window',a4rows=wk/'a4rows').items():assert sha(exe)==manifest[tag],tag
 assert sha(dist/'frozen.json')==manifest['prior'] and sha(tb/'panel.csv')==manifest['panel']
 for name in ['locked.list','Flux_8.dat','Mix_4.dat']:assert sha(wk/name)==sha(cash/name)
def run_log(cmd,cwd,path):
 with path.open('w')as f:
  t=time.monotonic();proc=subprocess.Popen(list(map(str,cmd)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT)
  pid,status,r=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status);wall=time.monotonic()-t
  assert proc.returncode==0,(path,proc.returncode)
  f.flush();os.fsync(f.fileno())
 return dict(cpu=r.ru_utime+r.ru_stime,wall=wall,kib=r.ru_maxrss)
def verifylog(log,truth,mode):
 text=log.read_text(errors='replace')
 v=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)
 assert v==truth,(str(log),len(v),len(truth),text[-210:])
 if mode=='Current':assert 'identity=0x'not in text
 else:assert 'identity='+identities[mode] in text,(mode,text[:146])
 if mode in ('Flux8','Mix4','A4'):assert 'mode='+mode in text
 return dict(log=sha(log),checked=len(v),secs=float(re.findall(r'Total Time:\s*([\d.]+) sec',text)[-1]))
def create(x):
 name=x['case'];id=x['cid'];w=folder(x);collect=w/'capture.json';ready=w/'issued.json'
 src,truth=original(x);stat=qual[name];hist=d5/'work'/(name+'.rich')
 raw0=w/'fields.bin';pkey=binroot/id.zfill(3);record=pkey.with_suffix('.pack');dest=pkey.with_suffix('.a4')
 if not collect.exists():
  obs=w/'collect.log';run_log([observer,'-b',src,'--SEIDecodedPictureHash=1'],w,obs)
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',obs.read_text())==truth and sha(src)==x['source']
  step=list(map(int,subprocess.check_output([align,hist,stat['regular'],stat['ep']],cwd=w,text=True).split()))
  assert len(step)==8 and step[-3:]==[int(x['frames']),0,0]
  sync(raw0);put(collect,json.dumps(dict(source=x['source'],app=manifest['reader'],digest=sha(raw0),checked=len(truth),audit=step,log=sha(obs))))
  (w/'aux.tmp').unlink()
 verify=json.loads(collect.read_text());assert verify['app']==manifest['reader'] and verify['digest']==sha(raw0) and verify['source']==x['source'] and verify['log']==sha(w/'collect.log')
 if ready.exists():
  d=json.loads(ready.read_text());assert d['mark']==sha(dist/'matrix.json')
  for v in d['points']:assert v['stream']==sha(file0(x,v['label']))
  return d['points']
 if not dest.exists():
  tmp=dest.with_suffix('.tmp');subprocess.run([wk/'a4rows',hist,tmp],cwd=d5,check=True)
  assert tmp.stat().st_size==int(stat['total'])*2;sync(tmp);tmp.replace(dest)
 with (w/'pack.log').open('w')as lg:subprocess.run([wk/'window',id],cwd=where,stdout=lg,stderr=lg,check=True)
 srcbytes=src.read_bytes();rows=[]
 for r,(key,body)in zip(read(pkey.with_suffix('.csv')),payload(srcbytes,record,list(codes),len(truth)),strict=True):
  assert key==int(r['id'])and int(r['frames'])==len(truth) and r['n']==stat['total']
  label=codes[key];enc=body if key==65535 else signal(body,0xB13E if key==567 else key)
  output=file0(x,label);output.write_bytes(enc);sync(output);digest=sha(output)
  if label=='Current':assert digest==x['source'] and body==srcbytes
  if label=='567':assert digest==ref[name,'567']['digest']
  ct=count(enc);assert len(enc)-len(body) in ([0]if key==65535 else [3,6])
  base={k:x[k]for k in ['cid','case','window','cfg','seq','start','frames','qp','fps','ref_bits','ref_rate','y','u','v','source']}
  rows.append(dict(**base,label=label,identity=identities[label],stream=digest,bits=ct,rate=ct*int(x['fps'])/int(x['frames'])/1000,events=r['n'],nominal=r['nominal'],payload=r['payload'],file_bits=8*len(enc),header=8*(len(enc)-len(body)),order=r['digest']))
 put(ready,json.dumps(dict(mark=sha(dist/'matrix.json'),points=rows)))
 record.unlink()
 return rows
def decode(x,r,key='once',core=4,order=0):
 mode=r['label'];w=folder(x);path=file0(x,mode);assert sha(path)==r['stream']
 lg=w/(key+'_'+mode+'.log');st=lg.with_suffix('.json');src,truth=original(x);a=decoders[mode]
 if st.exists():
  v=json.loads(st.read_text());assert v['app']==manifest[mode] and v['stream']==r['stream'] and v['core']==core and v['order']==order and v['log']==sha(lg)
  assert verifylog(lg,truth,mode)['checked']==len(truth);return v
 stats=run_log(['taskset','-c',str(core),a,'-b',path,'--SEIDecodedPictureHash=1'],d5 if mode=='A4'else root,lg)
 v=dict(cid=x['cid'],label=mode,job=key,core=core,order=order,stream=r['stream'],app=manifest[mode],**verifylog(lg,truth,mode),**stats)
 put(st,json.dumps(v));return v
def checkpoint(x):
 idx=points.index(x);all0=create(x)
 print('packed',x['case'],flush=True)
 z=[]
 for r in all0[::-1]:
  v=decode(x,r,core=2+4*(idx%2))
  z.append(dict(**r,checked=v['checked'],decoder=v['app'],log=v['log']))
 print('verified',x['case'],flush=True)
 return z
if __name__=='__main__':
 check_executables()
 if len(sys.argv)>1:
  for i in sys.argv[1:]:checkpoint(next(v for v in points if v['cid']==i))
 else:
  def lane(n):return sum([checkpoint(v)for v in points[n::2]],[])
  with cf.ThreadPoolExecutor(2)as pool:out=sum(pool.map(lane,[0,1]),[])
  export('ctc',out);print('verified all',len(out),sum(v['checked']for v in out))

