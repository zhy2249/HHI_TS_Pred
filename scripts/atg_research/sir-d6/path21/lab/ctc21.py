from twentyone import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import concurrent.futures as cf
import time
prior=root/"path5"
previous=root/'path2';where=previous/'work/ctc'
sys.path.append(str(previous/'lab'))
from pack import payload,signal,count
old=read(root/'path18/tables/ctc.csv')
index={(z['cid'],z['label']):z for z in old}
points=read(previous/'tables/panel.csv')
match={v['cid']:v for v in read(previous/'tables/match.csv')}
from ctc18 import data_dir as parent_dir,decoders as earlier,identities as prev_ids
codes={65535:'Current',567:'567',0xd694:'Wave18',0xd698:'Sum21',0xd699:'Split21',0xd69a:'Thin21',0xd69b:'Share21'}
frozen=list(codes.values())[3:]
labels=['Current','567','A4','Sum512','Pair17','Wave18']+frozen
decoders={**earlier,**{k:wk/('Read21'+k)for k in frozen}}
identities={**prev_ids,**{key:'0x%04X'%n for n,key in codes.items()if key in frozen}}
def origin(x):return where/'work/bvi'/x['cid'].zfill(3)
def folder(x):return wk/'ctc'/x['cid'].zfill(3)
def selected(x):return x['time']=='1'
def data_dir(x,l):return folder(x) if l in frozen else parent_dir(x,l)
def file0(x,l):return data_dir(x,l)/(l+'.bin')
def original(x):
 base=file0(x,'Current');truth=(origin(x)/'once_Current.log')
 assert x['source']==sha(base)==index[x['cid'],'Current']['stream'] and sha(truth)==index[x['cid'],'Current']['log']
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',truth.read_text(errors='replace'));assert len(md)==int(x['frames'])
 return base,md
def sync(path):
 with path.open('rb')as h:os.fsync(h.fileno())
def check_executables():
 old=json.loads((previous/'release/matrix.json').read_text())
 assert sha(previous/'tables/panel.csv')==old['panel']
 assert sha(dist/'frozen.json')=='bbade37bb805c8a2259c7447dedbc039fd1b8a2f458bafb2078aefc7548a66a3'
 for k,v in json.loads((dist/'frozen.json').read_text())['files'].items():assert sha(root/k)==v
 assert sha(where/'path2/work/Flux_8.dat')==sha(previous/'work/Flux_8.dat')
 old.update(json.loads((root/'path18/release/matrix18.json').read_text()))
 assert len([v for v in take('bvi_charges') if v['label']in frozen])==8
 assert all(float(v['vsWave18'])>=-.08 for v in take('bvi_charges') if v['label']in frozen)
 assert len(index)==352 and len(points)==44 and sum(map(selected,points))==6
 assert not ({a['source']for a in points}&{a['source']for a in co.values()})
 assert all(sha(decoders[a])==old[a] for a in labels[:6])
 serial=dict(addresses=sha(tb16/'keys_ctc.csv'),signs=sha(tb12/'sources_ctc.csv'),node_reader=old['node_reader'],alignment=old['alignment'],nodes=sha(prior/'tables/match.csv'),**{a:sha(b)for a,b in decoders.items()},writer=sha(wk/'replay21'),pair=sha(dist/'frozen.json'),panel=old['panel'],inputs=sha(root/'path18/tables/ctc.csv'),features=sha(previous/'tables/match.csv'),order=sha(where/'work/check.txt'))
 lock=dist/'matrix21.json'
 if not lock.exists():put(lock,json.dumps(serial,indent=2)+'\n')
 assert json.loads(lock.read_text())==serial
 export('panel',points)
 manifest.update(serial)
manifest={}
def baseline(x):
 cid=x['cid'];w=origin(x);base,md=original(x)
 v=match[cid];assert v['case']==x['case']
 assert sha(w/'fields.bin')==v['capture'] and sha(w/'collect.log')==v['capture_log']
 assert sha(d5/'work'/(x['case']+'.rich'))==x['rich']
 rec=next(l for l in (where/'work/check.txt').read_text().splitlines()if l.split()[0]==cid)
 assert rec.split()==[x[t0]for t0 in ['cid','title_id','cfg','frames','ref_bits','regular','ep']]+[str(d5/'work'/(x['case']+'.rich'))]
 for label in labels[:6]:
  row=index[cid,label]
  assert row['stream']==sha(file0(x,label))and sha(data_dir(x,label)/('once_'+label+'.log'))==row['log']and manifest[label]==row['decoder']
  assert md==re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(data_dir(x,label)/('once_'+label+'.log')).read_text(errors='replace'))
  assert row['case']==x['case']and count(file0(x,label).read_bytes())==int(row['bits'])
 return base,md
def create(x):
 cid=x['cid'];src,truth=baseline(x);w=folder(x);w.mkdir(exist_ok=True,parents=True)
 ready=w/'verified-streams.json';stem=w/'packet'
 assert x in points and len(truth)==int(x['frames']) and x['source']==sha(src)
 leaf=prior/'work/ctc'/cid.zfill(3)/'node'
 q=next(u for u in read(prior/'tables/match.csv')if u['cid']==cid)
 assert q['case']==x['case'] and q['node']==sha(leaf/'node.data')and q['nodeLog']==sha(leaf/'read.log')
 if ready.exists():
  d=json.loads(ready.read_text());assert d['mark']==sha(dist/'matrix21.json')
  for r in d['points']:assert r['stream']==sha(file0(x,r['label']))
  return d['points']
 f12=work12/'ctcsigns'/cid.zfill(3)
 a12=next(r for r in tab12('sources_ctc')if r['i']==cid)
 assert a12['raw']==sha(f12/'phase.bin') and a12['src']==x['source']and a12['log']==sha(f12/'trace.log')and a12['frames']==x['frames']
 u=next(r for r in tab16('keys_ctc')if r['i']==cid);addr=work16/'ctckeys'/cid.zfill(3)
 assert u['new']==sha(addr/'missing')and u['old']==x['extra']and u['src']==x['source'] and u['log']==sha(addr/'read.log')
 with (w/'pack.log').open('w')as lg:subprocess.run([wk/'replay21',cid,root,stem,leaf/'node.data',f12/'phase.bin',addr],cwd=where,stdout=lg,stderr=lg,check=True)
 data=src.read_bytes();out=[];record=stem.with_suffix('.pack')
 for r,(key,body)in zip(read(stem.with_suffix('.csv')),payload(data,record,list(codes),len(truth)),strict=True):
  assert key==int(r['id'])and int(r['frames'])==len(truth) and int(r['n'])==int(x['regular'])+int(x['ep'])
  label=codes[key];enc=body if key==65535 else signal(body,0xB13E if key==567 else key)
  if label not in frozen:
   b=index[cid,label];assert enc==file0(x,label).read_bytes() and r['digest']==b['order'] and r['payload']==b['payload']
   continue
  output=file0(x,label);output.write_bytes(enc);sync(output);digest=sha(output)
  ct=count(enc);assert len(enc)-len(body) in (3,6)
  base={k:x[k]for k in ['cid','case','window','cfg','seq','start','frames','qp','fps','ref_bits','ref_rate','y','u','v','source']}
  out.append(dict(**base,label=label,identity=identities[label],stream=digest,bits=ct,rate=ct*int(x['fps'])/int(x['frames'])/1000,events=r['n'],nominal=r['nominal'],payload=r['payload'],file_bits=8*len(enc),header=8*(len(enc)-len(body)),order=r['digest']))
 assert len(out)==4
 sync(stem.with_suffix('.csv'))
 put(ready,json.dumps(dict(mark=sha(dist/'matrix21.json'),points=out)))
 record.unlink()
 return out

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
 if mode in ('Share21','Thin21','Sum21','Split21','Sum512','Wave18','Scale4','Scale8','Flow4','Flow8','Proj4','Edge4','Fold16','C8','P128','A4'):assert 'mode='+mode in text
 return dict(log=sha(log),checked=len(v),secs=float(re.findall(r'Total Time:\s*([\d.]+) sec',text)[-1]))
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
 z=[index[x['cid'],k]for k in labels[:6]]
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
  export('ctc',out);print('verified all',len(out),sum(int(v['checked'])for v in out))

