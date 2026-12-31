from build35 import *
from charge21 import source,payload,signal,count
from ctc30 import cf,run_log
from streams import nal,typ
names={n:n for n,mode,c in plans}
dev=['30','35','62','66','86','89','118','121']
def folder(i):return work35/co[i]['part']/i.zfill(3)
def targets(part):return dev if part=='select'else [k for k,r in co.items()if r['part']=='check']
def first(expected,check,part,i,only):
 a=co[i];u=source[a['source']];src=Path(u['file'])
 assert a['part']==part==('check'if i not in dev else'select') and u['role']=='bvi'and 'BVI-DVC'in src.parts and a['source']==sha(src) and a['seq']==u['seq']
 w=folder(i);w.mkdir(exist_ok=True,parents=True);ok=w/'ok.json';stem=w/'verify';writer=work35/'write35'
 meta=dict(writer=sha(writer),source=sha(src),cfg=a['cfg'],seq=a['seq'],frames=a['frames'],qp=a['qp'],i=i)
 if part=='check':meta.update(freeze=sha(pub35/'frozen.json'))
 if ok.exists():
  old=json.loads(ok.read_text());assert old['meta']==meta and old['signals']==sha(stem.with_suffix('.csv'))
  for r in old['records']:
   n=r['label'];assert sha(w/(n+'.bin'))==r['stream']
   if r['program']:assert r['program']==sha(exe(n))and r['log']==sha(w/(n+'.log'))
  return old['records']
 assert not only
 with (w/'replay.log').open('w')as f:subprocess.run([writer,part,i,stem],cwd=root,stdout=f,stderr=f,check=True)
 raw=src.read_bytes();pack=stem.with_suffix('.pack');out=[]
 for r,(key,body)in zip(read(stem.with_suffix('.csv')),payload(raw,pack,list(codes),int(a['frames'])),strict=True):
  n=codes[key];assert key==int(r['id'])and r['frames']==a['frames'] and r['converted']=='0'
  enc=body if key==65535 else signal(body,0xb13e if key==567 else key)
  output=w/(n+'.bin');program='';log='';checked=0
  with output.open('wb')as f:f.write(enc);f.flush();os.fsync(f.fileno())
  if key==65535:assert raw==body
  if n not in names:
   if (i,n)in check:assert check[i,n]['stream']==sha(output),(i,n)
   assert (i,n)in check
  else:
   if part=='select':
    z=expected[i,names[n]];assert (r['payload'],r['digest'])==(z['payload'],z['digest'])
   file=w/(n+'.log');program=sha(exe(n))
   run_log([exe(n),'-b',output,'--SEIDecodedPictureHash=1'],root,file)
   s=file.read_text(errors='replace');truth=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',s)
   assert truth==u['md5']and len(truth)==int(a['frames']),(n,i,len(truth),len(u['md5']))
   assert 'SIR-D6-35-R1 mode='+n in s and f'identity=0x{key:04X}'in s
   log=sha(file);checked=len(truth)
  assert count(raw)-count(enc)==8*(len(raw)-len(enc))
  out.append(dict(i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],label=n,stream=sha(output),program=program,log=log,frames=r['frames'],checked=checked,events=r['n'],digest=r['digest'],payload=r['payload'],bits=count(enc),fileBits=8*len(enc),nominal=r['nominal']))
 put(ok,json.dumps(dict(meta=meta,records=out,signals=sha(stem.with_suffix('.csv')))));pack.unlink()
 return out
def test(part,only=False):
 if part=='check':
  from lock35 import lock
  lock(True)
 indices=targets(part)
 ref={(r['i'],r['label']):r for r in tab34('native_'+part)}
 expected={}
 if part=='select':
  for label,q in [('Pool35','Radius34'),('End35','P16e1')]:
   for row in tab35('feedback_'+q):
    if row['plan']=='3'and row['shift']=='0':expected[row['i'],label]=row
  for row in tab35('more'):
   if row['id']=='21':expected[row['i'],'Line35']=row
  assert len(expected)==75
 out=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for i,r in zip(indices,pool.map(lambda i:first(expected,ref,part,i,only),indices)):
   out.extend(r)
   if not only:print(i,len(out),flush=True)
 assert len(out)==len(indices)*6
 s='native_'+part
 if not only:save35(s,out)
 assert tab35(s)==[{k:str(v)for k,v in z.items()}for z in out]
 for r in out:
  if not r['program']:continue
  md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(folder(r['i'])/(r['label']+'.log')).read_text(errors='replace'))
  assert md==source[co[r['i']]['source']]['md5']and len(md)==int(r['frames'])
 print(part,len(out),sum(int(x['checked'])for x in out))
def bad():
 out=[]
 for n in names:
  for tag in [*codes.values(),'Unknown']:
   if tag==n:continue
   h,b=nal((folder(dev[0])/((tag if tag!='Unknown'else 'Current')+'.bin')).read_bytes())[0];assert typ(b)==17
   data=signal(h+b,0xd6ff)if tag=='Unknown'else h+b
   f=work35/('wrong_'+tag+'.sps');f.write_bytes(data)
   r=subprocess.run([exe(n),'-b',f],cwd=root,text=True,capture_output=True)
   err='expected D6-35 signal'if tag=='Current'else 'expected unique SIR-D6-35 identity'
   assert r.returncode and 'POC 'not in r.stdout and err in r.stdout+r.stderr
   out.append(dict(label=n,source=tag,frames=0,code=r.returncode,reason=err))
 assert len(out)==18;save35('negative',out)
if __name__=='__main__':
 test(sys.argv[1])
 if sys.argv[1]=='select':bad()
