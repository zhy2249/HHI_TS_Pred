from sign_reader import *
from batch import byhash,cf
from functools import lru_cache
@lru_cache()
def sig():return sha(reader)
def getone(id):
 r=co[str(id)];i=int(id);folder=wk/'sign'/f'{i:03d}';folder.mkdir(exist_ok=True,parents=True)
 v=byhash[r['source']];src=Path(v['file']);assert v['role']=='bvi' and r['seq']==v['seq'] and r['cfg']==v['config'] and src.suffix=='.bin' and 'BVI-DVC'in src.parts and 'Bitstreams'in src.parts
 assert r['part']in ('train','select','check')
 flag=folder/'verified.json';f=folder/'keys.raw';g=folder/'choice.raw';log=folder/'read.log'
 if flag.exists():
  z=json.loads(flag.read_text())
  assert z['src']==r['source']and z['binary']==sig() and z['keys']==sha(f) and z['labels']==sha(g) and sha(log)==z['log']
  return z
 assert sha(src)==r['source']
 with log.open('w')as stream:subprocess.run([reader,'-b',src,'--SEIDecodedPictureHash=1'],cwd=folder,check=True,stderr=subprocess.STDOUT,stdout=stream)
 assert sha(src)==r['source'] and len(v['md5'])==int(r['frames'])
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())==v['md5']
 assert f.stat().st_size%48==0 and g.stat().st_size>0
 for path in (f,g,log):
  with path.open('rb')as fh:os.fsync(fh.fileno())
 z=dict(i=i,part=r['part'],frames=r['frames'],src=r['source'],groups=f.stat().st_size//48,keys=sha(f),labels=sha(g),log=sha(log),binary=sig())
 put(flag,json.dumps(z));fd=os.open(folder,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
 return z
def batch(part,n):
 assert part in ('train','select')
 items=[k for k,r in co.items() if r['part']==part][:n]
 rows=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for z in pool.map(getone,items):
   rows.append(z);print(len(rows),z['i'],z['frames'],z['groups'],flush=True)
 export('sign_source_'+part,rows)
if __name__=='__main__':batch(sys.argv[1],int(sys.argv[2]))
