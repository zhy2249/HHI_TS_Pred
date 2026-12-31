from five import *
import concurrent.futures as cf,shlex
hh=p/'e10-q2/HHI';lib=hh/'source/Lib/DecoderLib';bd=hh/'build/vscode-r/source';exe=wk/'NodeRead'
def gen():
 s=(lab/'provider.hpp').read_text().replace('#include "fields.hpp"','#include "fields.hpp"\n#include "site5.hpp"')
 s=s[:s.index('inline void save')]+'''inline node5::Position last{};
inline unsigned event=0;
inline bool dirty=true;
template<class S,class P>void tap(const S&s,const P&p){node5::read(last,event,s,p);dirty=true;}
inline void blank(){last={};last.at=event;dirty=true;}
inline void save(Mark &a){
 static FILE*fn=std::fopen("node.data","wb");
 static FILE*fv=std::fopen("exact.tmp","wb");
 if(dirty){if(!fn||std::fwrite(&last,sizeof(last),1,fn)!=1)std::abort();dirty=false;}
 uint16_t row[]={a.t,a.u,a.r};
 if(!fv||std::fwrite(row,sizeof(row),1,fv)!=1)std::abort();
 event++;fence=0;
}
'''+s[s.index('inline void ep'):]
 put(srcdir/'observe_node.hpp',s)
 obj=[]
 for name in ['CABACReader','BinDecoder','VLCReader']:
  txt=(work/(name+'.cpp')).read_text().replace('provider.hpp','observe_node.hpp')
  if name=='CABACReader':
   marker='e10::enterNode(m_binDecoder.path, cs, partitioner, canSpl, cuRestrictedLeft[ch], cuRestrictedAbove[ch]);'
   assert txt.count(marker)==1
   txt=txt.replace(marker,marker+'\n    origin6::tap(m_binDecoder.path,partitioner);').replace('origin6::fence|=1;','origin6::blank();origin6::fence|=1;')
  if name=='BinDecoder':txt=txt.replace('  path.start();','  path.start();\n  origin6::blank();')
  f=wk/(name+'N.cpp');put(f,txt);o=f.with_suffix('.o')
  flags=(bd/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
  args=sum([shlex.split(v.split(' = ')[1])for v in flags.splitlines()if v.startswith('CXX_')],[])
  subprocess.run(['g++','-I'+str(srcdir),'-I'+str(lab),'-I'+str(lib),*args,'-c',f,'-o',o],check=True)
  obj.append(o)
 dr=bd/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o')
 args[i+1]=exe;args[i:i]=obj;subprocess.run(args,cwd=dr,check=True)
 compile5('order')
 print(sha(exe))
sources={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
def one(x):
 i=x['i'];z=sources[x['source']];f=Path(z['file'])
 assert f.suffix=='.bin'and 'BVI-DVC'in f.parts and 'Bitstreams'in f.parts and z['role']=='bvi'and x['cfg']==z['config']
 assert z['seq']==x['seq']and sha(f)==x['source']
 return get(i,wk/'nodes'/i.zfill(3),x,f,z['md5'],d5/'bvi'/i.zfill(3)/'sample.rich')
def get(i,h,x,f,expect,path):
 h.mkdir(exist_ok=True,parents=True);record=h/'verified.json';data=h/'node.data';log=h/'read.log';events=h/'exact.tmp'
 if record.exists():
  r=json.loads(record.read_text());assert r['app']==sha(exe)and r['src']==x['source']and r['node']==sha(data)and r['log']==sha(log)
  return r
 with log.open('w')as out:subprocess.run([exe,'-b',f,'--SEIDecodedPictureHash=1'],stdout=out,stderr=out,check=True,cwd=h)
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())
 assert md==expect and len(md)==int(x['frames'])and sha(f)==x['source']and sha(path)==x['rich']
 checks=subprocess.check_output([wk/'order',path,x['regular'],x['ep']],cwd=h,text=True).split()
 assert checks[0]==x['frames']and int(checks[1])==int(x['regular'])+int(x['ep'])
 with data.open('rb')as g:os.fsync(g.fileno())
 r=dict(i=i,app=sha(exe),src=x['source'],node=sha(data),log=sha(log),**dict(zip('frames events nodes active'.split(),checks)))
 put(record,json.dumps(r));events.unlink();return r
if __name__=='__main__':
 if sys.argv[1]=='build':gen()
 else:
  for part in sys.argv[1:]:
   if part not in ['train','select','check']:print(one(co[part]));continue
   sel=[r for r in co.values()if r['part']==part];out=[]
   with cf.ThreadPoolExecutor(2)as pool:
    for v in pool.map(one,sel):out.append(v);print(part,len(out),v['i'],v['nodes'],flush=True)
   export('nodes_'+part,out)

