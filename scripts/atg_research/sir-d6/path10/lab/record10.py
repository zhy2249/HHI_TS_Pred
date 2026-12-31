from ten import *
import concurrent.futures as cf,shlex
hh=p/'e10-q2/HHI';lib=hh/'source/Lib/DecoderLib';bd=hh/'build/vscode-r/source';exe=work10/'Observe10'
def tap(txt):
 for a,b in [
 ('#include "CommonLib/MatrixIntraPrediction.h"','#include "CommonLib/MatrixIntraPrediction.h"\n#include "read10.hpp"'),
 ('origin6::fence|=1;', 'context10::blank();origin6::fence|=1;'),
 ('origin6::fence|=2;', 'context10::blank();origin6::fence|=2;'),
 ('// residual data ( coded block flags + transform coefficient levels )','context10::start10(cu);'),
 ('cu_residual(cu, partitioner, cuCtx);','cu_residual(cu, partitioner, cuCtx);\n  context10::blank();'),
 ('transform_unit_last(tu, cuCtx, partitioner);','context10::entry10(tu);\n    transform_unit_last(tu, cuCtx, partitioner);'),
 ('ts_flag(tu, compID);','context10::pos10(tu, compID);\n  ts_flag(tu, compID);'),
 ('tu.lastPos[compID] = cctx.scanPosLast();','tu.lastPos[compID] = cctx.scanPosLast();\n  context10::now.end[compID]=tu.lastPos[compID]+1;context10::dirty=true;'),
 ('nst_idx(tu, cuCtx);','context10::now.step=7;context10::now.plane=0;context10::dirty=true;\n    nst_idx(tu, cuCtx);'),
 ('transform_unit_coef(tu, cuCtx, partitioner);','context10::ready10(tu);\n    transform_unit_coef(tu, cuCtx, partitioner);'),
 ('origin6::fence|=8;', 'context10::plane10(compID);origin6::fence|=8;'),
 ('transform_unit_sign(tu, partitioner);','context10::sign10(tu);\n    transform_unit_sign(tu, partitioner);')]:
  assert txt.count(a)==1,(a,txt.count(a));txt=txt.replace(a,b)
 return txt
def gen():
 s=(lab/'provider.hpp').read_text().replace('#include "fields.hpp"','#include "fields.hpp"\n#include "context10.hpp"')
 s=s[:s.index('inline void save')]+'''inline unsigned event=0;
inline void save(Mark&a){
 static FILE*fn=std::fopen("mode.data","wb");
 static FILE*fv=std::fopen("exact.tmp","wb");
 if(context10::dirty){
  auto&v=context10::now;v.at=event;if(!fn||std::fwrite(&v,sizeof v,1,fn)!=1)std::abort();
  context10::dirty=false;
 }
 uint16_t row[]={a.t,a.u,a.r};
 if(!fv||std::fwrite(row,sizeof row,1,fv)!=1)std::abort();
 event++;fence=0;
}
'''+s[s.index('inline void ep'):]
 put(lab10/'observer.hpp',s)
 obj=[]
 for name in ['CABACReader','BinDecoder','VLCReader']:
  txt=(root/'work'/(name+'.cpp')).read_text().replace('provider.hpp','observer.hpp')
  if name=='CABACReader':txt=tap(txt)
  if name=='BinDecoder':txt=txt.replace('  path.start();','  path.start();\n  context10::blank();')
  f=work10/(name+'O.cpp');put(f,txt);o=f.with_suffix('.o')
  flags=(bd/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
  args=sum([shlex.split(v.split(' = ')[1]) for v in flags.splitlines()if v.startswith('CXX_')],[])
  subprocess.run(['g++','-I'+str(lab10),'-I'+str(lab),'-I'+str(lib),*args,'-c',f,'-o',o],check=True)
  obj.append(o)
 dr=bd/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o')
 args[i+1]=exe;args[i:i]=obj;subprocess.run(args,cwd=dr,check=True)
 build10('verify10')
 print(sha(exe))

sources={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
def one(x):
 i=x['i'];z=sources[x['source']];f=Path(z['file'])
 assert f.suffix=='.bin'and 'BVI-DVC'in f.parts and 'Bitstreams'in f.parts and z['role']=='bvi'and x['cfg']==z['config']
 assert z['seq']==x['seq']and sha(f)==x['source']
 return get(i,work10/'snap'/i.zfill(3),x,f,z['md5'],d5/'bvi'/i.zfill(3)/'sample.rich')
def get(i,h,x,f,expect,path):
 h.mkdir(exist_ok=True,parents=True);record=h/'verified.json';data=h/'mode.data';log=h/'read.log';events=h/'exact.tmp'
 if record.exists():
  r=json.loads(record.read_text());assert r['app']==sha(exe)and r['src']==x['source']and r['capture']==sha(data)and r['log']==sha(log)
  return r
 with log.open('w')as out:subprocess.run([exe,'-b',f,'--SEIDecodedPictureHash=1'],stdout=out,stderr=out,check=True,cwd=h)
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())
 assert md==expect and len(md)==int(x['frames'])and sha(f)==x['source']and sha(path)==x['rich']
 checks=subprocess.check_output([work10/'verify10',path,x['regular'],x['ep']],cwd=h,text=True).split()
 assert checks[0]==x['frames']and int(checks[1])==int(x['regular'])+int(x['ep'])
 with log.open('rb')as f0:os.fsync(f0.fileno())
 with data.open('rb')as g:os.fsync(g.fileno())
 r=dict(i=i,app=sha(exe),src=x['source'],capture=sha(data),log=sha(log),**dict(zip('frames events nodes active'.split(),checks)))
 put(record,json.dumps(r));events.unlink();return r
if __name__=='__main__':
 if sys.argv[1]=='build':gen()
 else:
  for part in sys.argv[1:]:
   if part not in ['train','select','check']:print(one(co[part]));continue
   sel=[r for r in co.values()if r['part']==part];out=[]
   with cf.ThreadPoolExecutor(2)as pool:
    for v in pool.map(one,sel):out.append(v);print(part,len(out),v['i'],v['nodes'],flush=True)
   save10('snap_'+part,out)

