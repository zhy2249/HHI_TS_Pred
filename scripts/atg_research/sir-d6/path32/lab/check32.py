from thirtytwo import *
from charge21 import source,payload,signal,count
import concurrent.futures as cf
codes={65535:'Current',0xd721:'Slim30',0xd741:'Warm32',0xd742:'Few32',0xd743:'Rare32'}
def exe(name):return work32/name/('Read'+name)
def folder(i):return work32/co[i]['part']/i.zfill(3)
def evalone(i,expected,compare):
 a=co[i];part=a['part'];item=source[a['source']];src=Path(item['file'])
 assert part in ('select','check')and 'BVI-DVC'in src.parts and a['source']==sha(src)
 w=folder(i);w.mkdir(exist_ok=True,parents=True);ok=w/'ok.json';stem=w/'prior';app=work32/'write32'
 if ok.exists():
  old=json.loads(ok.read_text());assert old['writer']==sha(app)
  for r in old['records']:
   n=r['label'];assert sha(w/(n+'.bin'))==r['stream']
   if r['program']:assert r['program']==sha(exe(n))and r['log']==sha(w/(n+'.log'))
  return old['records']
 with (w/'replay.log').open('w')as f:subprocess.run([app,part,i,stem],cwd=root,stdout=f,stderr=f,check=True)
 raw=src.read_bytes();pack=stem.with_suffix('.pack');out=[]
 for r,(key,body)in zip(read(stem.with_suffix('.csv')),payload(raw,pack,list(codes),int(a['frames'])),strict=True):
  n=codes[key];assert key==int(r['id'])and r['frames']==a['frames'] and r['converted']=='0'
  enc=body if key==65535 else signal(body,key);program='';log='';checked=0
  output=w/(n+'.bin')
  with output.open('wb')as f:f.write(enc);f.flush();os.fsync(f.fileno())
  if key==65535:assert raw==body
  else:
   x=expected[i,{'Slim30':'S0','Warm32':'S22','Few32':'SF','Rare32':'SU'}[n]]
   assert (r['digest'],r['payload'])==(x['digest'],x['payload'])
   if key==0xd721:
    assert compare[i]['stream']==sha(output)
   else:
    file=w/(n+'.log');program=sha(exe(n))
    with file.open('w')as f:rc=subprocess.run([exe(n),'-b',output,'--SEIDecodedPictureHash=1'],cwd=root,stdout=f,stderr=f);f.flush();os.fsync(f.fileno())
    s=file.read_text(errors='replace');truth=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',s)
    assert rc.returncode==0 and truth==item['md5'],(i,n,len(truth),len(item['md5']),s[-210:])
    assert 'mode='+n in s and f'identity=0x{key:04X}'in s
    checked=len(truth);log=sha(file)
  out.append(dict(i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],label=n,stream=sha(output),program=program,log=log,frames=r['frames'],checked=checked,events=r['n'],digest=r['digest'],payload=r['payload'],bits=count(enc),fileBits=8*len(enc)))
 put(ok,json.dumps(dict(writer=sha(app),records=out)));pack.unlink()
 return out
def verify(part,ids):
 points=['30','35','62','66','86','89','118','121']if part=='select'else [q for q,r in co.items()if r['part']=='check']
 exp={(r['i'],r['name']):r for r in tab32('project_'+part)}
 ref={r['i']:r for r in tab30('pre'if part=='select'else'review')if r['label']=='Slim30'}
 ready=ids or points;out=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for i,r in zip(ready,pool.map(lambda i:evalone(i,exp,ref),ready)):
   out+=r;print(i,len(out),flush=True)
 if not ids:save32('native_'+part,out)
if __name__=='__main__':verify(sys.argv[1],sys.argv[2:])

