from thirtyone import *
from charge21 import source,payload,signal,count
import concurrent.futures as cf
from codec31 import cards
codes={65535:'Current',**{q[2]:q[0]for q in cards}}
def exe(name):return work31/name/('Read'+name)
def expected(part):
 a={}
 for tag,n,_,which,case in cards:
  if part=='select':
   origin=tab31('plan_select'if which=='small'else 'few_select')
   key={1:'22',2:'2',4:'29'}[n]
  else:
   origin=tab31(which+'_check');key=case
  for q in origin:
   if q['id']==key:a[q['i'],tag]=q
 return a
def validate(i,part,exp):
 v=co[i];assert v['part']==part;w=work31/part/i.zfill(3);w.mkdir(exist_ok=True,parents=True)
 ref=source[v['source']];src=Path(ref['file']);assert ref['role']=='bvi'and sha(src)==v['source']and 'BVI-DVC'in src.parts
 md=ref['md5'];assert len(md)==int(v['frames'])
 saved=w/'ok.json';stem=w/'actual';data=src.read_bytes();app=sha(work31/'write31')
 if saved.exists():
  mark=json.loads(saved.read_text());assert mark['source']==v['source']and mark['writer']==app
  for r in mark['rows']:
   if r['label']=='Current':continue
   name=r['label']
   assert sha(exe(name))==r['reader']and sha(w/(name+'.bin'))==r['stream']and sha(w/(name+'.log'))==r['log']
   assert exp[i,name]['digest']==r['digest']
  return mark['rows']
 with (w/'writer.log').open('w')as f:subprocess.run([work31/'write31','work/'+part+'.txt',i,stem],cwd=root,check=True,stdout=f,stderr=f)
 raw=read(stem.with_suffix('.csv'));out=[]
 for r,(code,body)in zip(raw,payload(data,stem.with_suffix('.pack'),list(codes),len(md)),strict=True):
  label=codes[code];assert int(r['id'])==code and r['converted']=='0' and int(r['n'])==int(v['regular'])+int(v['ep'])and r['ep']==v['ep']
  signalbits=0;checked=0;program='';loghash=''
  if code==65535:
   assert body==data;enc=body
   assert r['digest']==exp[i,'Pair31']['base_digest'] and r['payload']==exp[i,'Pair31']['base']
  else:
   exp0=exp[i,label];assert exp0['digest']==r['digest']and exp0['total']==r['payload']and abs(float(exp0['nominal'])-float(r['nominal']))<.001
   enc=signal(body,code);signalbits=8*(len(enc)-len(body))
   path=w/(label+'.bin')
   with path.open('wb')as f:f.write(enc);f.flush();os.fsync(f.fileno())
   reader=exe(label);program=sha(reader);lg=w/(label+'.log')
   with lg.open('w')as f:
    proc=subprocess.run([reader,'-b',path,'--SEIDecodedPictureHash=1'],cwd=w,stdout=f,stderr=f,timeout=180)
    f.flush();os.fsync(f.fileno())
   txt=lg.read_text(errors='replace');truth=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt)
   assert proc.returncode==0 and truth==md,(i,label,len(truth),len(md),txt[-210:])
   assert 'SIR-D6-31-R1 mode='+label in txt and 'modelFile=off'in txt and f'identity=0x{code:04X}'in txt
   checked=len(truth);loghash=sha(lg)
  size=int(v['bits']);assert size==8*len(data)and len(enc)-len(data)==(count(enc)-count(data))/8
  out.append(dict(i=i,part=part,seq=v['seq'],cfg=v['cfg'],qp=v['qp'],frames=v['frames'],label=label,identity=hex(code),ref=size,bits=8*len(enc),charge=count(enc),signal=signalbits,checked=checked,payload=r['payload'],digest=r['digest'],events=r['n'],reader=program,stream=hashlib.sha256(enc).hexdigest(),log=loghash))
 put(saved,json.dumps(dict(source=v['source'],writer=app,rows=out)))
 stem.with_suffix('.pack').unlink()
 return out
def run(part,subset):
 assert part in ('select','check')
 exp=expected(part);ids=[i for i in co if co[i]['part']==part]
 if subset:ids=subset
 result=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for i,r in zip(ids,pool.map(lambda i:validate(i,part,exp),ids)):
   result.extend(r);print(i,len(result),flush=True)
 if not subset:save31(part+'_actual',result)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
