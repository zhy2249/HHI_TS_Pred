from twentythree import *
import concurrent.futures as cf
from charge21 import source,snapshot,payload,signal,count
codes={65535:'Current',567:'567',0xd699:'Split21',**{int(x['code'],16):x['name']for x in tab23('cards')}}
cand=list(codes.values())[3:]
baseline={(r['i'],r['label']):r for r in tab21('bvi_bits')}
def exe(tag):return work23/tag/('Read'+tag)
def evaluate(i,dev):
 a=co[i];assert a['part']==('select'if dev else 'check')
 n=i.zfill(3);item=source[a['source']];src=Path(item['file'])
 assert item['role']=='bvi'and 'BVI-DVC'in src.parts and sha(src)==a['source']and item['seq']==a['seq']
 h=work23/('dev'if dev else 'review')/n;h.mkdir(exist_ok=True,parents=True);stem=h/'verify'
 b=stem.with_suffix('.pack')
 sign=(root/'path4'if dev else work12.parent)/'work/signs'/n/'phase.bin'
 if not dev:
  q,=[z for z in tab16('keys_check')if z['i']==i]
  assert sha(work16/'keys'/n/'missing')==q['new']and sha(d5/'bvi'/n/'sample.extra')==q['old']and q['src']==a['source']
  v=snapshot[i];assert sha(sign)==v['raw']and v['src']==a['source']
  key=sha(pub23/'frozen.json')
 u=sha(work23/'replay23');lock=h/'done.json'
 if lock.is_file():
  saved=json.loads(lock.read_text());assert saved['app']==u and saved['src']==a['source'] and sha(stem.with_suffix('.csv'))==saved['csv']
  if not dev:assert saved['key']==key
  return saved['rows']
 with (h/'write.log').open('w')as log:
  subprocess.run([work23/'replay23',i,root,stem,work5node(n),sign,work16/'keys'/n,'work/select.txt'if dev else 'work/check.txt'],cwd=root,check=True,stdout=log,stderr=log)
 d=src.read_bytes();den=int(a['bits']);assert len(d)*8==den
 out=[]
 for q,(k,body)in zip(read(stem.with_suffix('.csv')),payload(d,b,list(codes),int(a['frames'])),strict=True):
  assert int(q['id'])==k and int(q['n'])==int(a['regular'])+int(a['ep'])and q['frames']==a['frames']
  tag=codes[k];enc=body if k==65535 else signal(body,k if k!=567 else 0xb13e)
  dig=hashlib.sha256(enc).hexdigest()
  if k==65535:assert d==body
  if not dev and tag in ('Current','567','Split21'):
   r=baseline[i,tag];assert dig==r['digest']and q['digest']==r['rowhash']
  if dev and k==0xd699:assert enc==(work21/'dev'/n/'Split21.bin').read_bytes()
  if dev and tag in cand:
   f,=[z for z in tab23('cards')if z['name']==tag]
   x,=[z for z in tab23('cross_select')if z['i']==i and z['base']==f['base'] and z['id']==f['entry'] and z['period']=='1' and z['pack']==z['mean']=='1']
   assert x['digest']==q['digest']and x['payload']==q['payload']
   w=h/(tag+'.bin');w.write_bytes(enc)
   lg=h/(tag+'.log')
   with lg.open('w')as dst:subprocess.run([exe(tag),'-b',w,'--SEIDecodedPictureHash=1'],cwd=root,stdout=dst,stderr=dst,check=True)
   txt=lg.read_text();assert 'mode='+tag in txt and f'identity=0x{k:04X}'in txt
   md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt);assert md==item['md5']and len(md)==int(a['frames'])
   out.append(dict(i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],frames=a['frames'],label=tag,app=sha(exe(tag)),stream=dig,log=sha(lg),n=q['n'],digest=x['digest'],payload=x['payload'],bits=count(enc)))
  if not dev:
   assert den-8*len(enc)==count(d)-count(enc)
   out.append(dict(i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],frames=a['frames'],label=tag,stream=dig,n=q['n'],digest=q['digest'],nominal=q['nominal'],payload=q['payload'],bits=count(enc),fileBits=len(enc)*8))
 lockdata=dict(app=u,src=a['source'],rows=out,csv=sha(stem.with_suffix('.csv')),key='pre'if dev else key)
 put(lock,json.dumps(lockdata)+'\n');b.unlink()
 return out
def work5node(n):return root/'path5/work/nodes'/n/'node.data'
def main(dev):
 indices=['30','35','62','66','86','89','118','121']if dev else [i for i in co if co[i]['part']=='check']
 out=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for i,r in zip(indices,pool.map(lambda i:evaluate(i,dev),indices)):
   out.extend(r);print(i,len(out),flush=True)
 assert len(out)==(32 if dev else 245)
 save23('pre'if dev else 'review',out)
if __name__=='__main__':
 assert sys.argv[1]in ('dev','check');main(sys.argv[1]=='dev')
