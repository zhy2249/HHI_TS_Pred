from common import *
from sign_reader import src,cm,lib,shlex
from batch import byhash,cf
import struct
program=wk/'TailShadow'
def one(s,a,b):
 assert s.count(a)==1;s=s.replace(a,b);return s
def build():
 body=(lib/'DecoderLib/BinDecoder.cpp').read_text()
 body=one(body,'  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;', '''  const unsigned row=raw;
  const bool withheld=ctxId>=1299&&ctxId<1307;
  CHECK(path.mode!=567,"requires 567 observation");
  const unsigned fresh=withheld?raw:path.run(ctxId,raw,probModel);''')
 body=one(body,'  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);','  uint32_t lpsRange=probModel.getLPS(m_range);')
 body=one(body,'  if (path.mode) path.advance(ctxId, raw, row, bin);','''  if(withheld)path.advance(ctxId,256,256,0);else path.advance(ctxId,raw,row,bin);
  static FILE* dump6=std::fopen("regular.alt","wb");
  uint16_t record6[]={uint16_t(ctxId+2048*bin),uint16_t(raw),uint16_t(fresh)};
  if(!dump6||std::fwrite(record6,sizeof record6,1,dump6)!=1)std::abort();''')
 f=wk/'Shadow.cpp';o=f.with_suffix('.o');put(f,body)
 flags=(cm/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
 opts=sum([shlex.split(t.split(' = ')[1])for t in flags.splitlines()if t.startswith('CXX_')],[])
 subprocess.run(['g++','-I'+str(lib/'DecoderLib'),*opts,'-c',f,'-o',o],check=True)
 dr=cm/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o');args[i+1]=str(program);args[i:i]=[str(o),str(work/'VLCReader.o')]
 subprocess.run(args,cwd=dr,check=True)
 print(sha(program),flush=True)
def get_one(i):
 r=co[i];assert r['part']=='select';d=wk/'sign'/('%03d'%int(i))
 v=byhash[r['source']];f=Path(v['file']);assert v['role']=='bvi'and v['seq']==r['seq']and f.suffix=='.bin'and 'BVI-DVC'in f.parts and sha(f)==r['source']
 lg=d/'counter.log';mark=d/'regular.alt';stamp=d/'shadow.json'
 if stamp.exists():
  a=json.loads(stamp.read_text());assert a['src']==r['source']and a['digest']==sha(mark)and a['exe']==sha(program);return a
 with lg.open('w')as dest:subprocess.run([program,'-b',f,'--SEIDecodedPictureHash=1'],cwd=d,check=True,stdout=dest,stderr=subprocess.STDOUT)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',lg.read_text())==v['md5']and len(v['md5'])==int(r['frames'])
 assert sha(f)==r['source']and mark.stat().st_size==6*int(r['regular'])
 a=dict(i=i,src=r['source'],digest=sha(mark),log=sha(lg),exe=sha(program),frames=r['frames'])
 for z in [mark,lg]:
  with z.open('rb')as g:os.fsync(g.fileno())
 put(stamp,json.dumps(a));return a
if __name__=='__main__':
 build();sel=[i for i,x in co.items()if x['part']=='select']
 with cf.ThreadPoolExecutor(2)as pool:
  ready=[]
  for a in pool.map(get_one,sel):print(a['i'],flush=True);ready.append(a)
 export('shadow',ready)
