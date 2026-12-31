from eight import *
srcdir6=srcdir;srcdir=lab8;wk=work8;export=save8
hh=p/'e10-q2/HHI';lib=hh/'source/Lib/DecoderLib';bd=hh/'build/vscode-r/source'
sources={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}

import shlex
store=wk/'context2';exe=store/'CheckCtx'
def build():
 store.mkdir(exist_ok=True)
 s=(lab/'provider.hpp').read_text()
 s=s[:s.index('inline void save')]+'''inline void save(Mark&a){if((a.t&2047)==1362)ctxprobe::observeEP(a.t>>11);fence=0;}
'''+s[s.index('inline void ep'):]
 put(srcdir/'ctx_provider.hpp',s.replace('namespace origin6{','namespace ctxprobe{void observeEP(unsigned);}\nnamespace origin6{'))
 objs=[]
 for name in ['CABACReader','BinDecoder','DecSlice']:
  if name=='DecSlice':
   t=(lib/'DecSlice.cpp').read_text()
   t=t.replace('#include <vector>', '#include <vector>\nnamespace ctxprobe{void above(BinStoreVector*);}')
   mark='      cabacReader.updateCtxs(getBinVector(ctuXPosInCtus));'
   assert t.count(mark)==1
   t=t.replace(mark,'      ctxprobe::above(getBinVector(ctuXPosInCtus));\n'+mark)
  else:t=(work/(name+'.cpp')).read_text().replace('"provider.hpp"','"ctx_provider.hpp"')
  if name=='BinDecoder':
   t=t.replace('#include "BinDecoder.h"','#include "BinDecoder.h"\n#include "context_hook.hpp"')
   t=t.replace('  path.start();','  path.start();ctxprobe::reset();')
   t=t.replace('  origin6::regular(ctxId,bin,raw,side,path,probModel);','  ctxprobe::test(ctxId,probModel,bin,path,raw,side);')
  f=store/(name+'Ctx.cpp');o=f.with_suffix('.o');put(f,t)
  flags=(bd/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text();args=sum([shlex.split(t.split(' = ')[1])for t in flags.splitlines()if t.startswith('CXX_')],[])
  subprocess.run(['g++','-I'+str(srcdir),'-I'+str(lab),'-I'+str(lib),*args,'-c',f,'-o',o],check=True)
  objs.append(o)
 obj=store/'calc.o'
 subprocess.run(['g++','-I'+str(lab),'-I'+str(src7),'-I'+str(srcdir6),'-I'+str(L5),'-I'+str(root/'path4/lab'),'-I'+str(root/'path3/lab'),'-I'+str(root/'path2/lab'),'-std=c++17','-O3','-march=native','-c',srcdir/'context_eval.cpp','-o',obj],check=True)
 objs.extend([obj,work/'VLCReader.o'])
 dr=bd/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 print('app',sha(exe))
def picks():
 ids=[]
 for name,rows in by([x for x in co.values()if x['part']=='select'],lambda x:x['seq']).items():
  selected=min(set(int(x['qp']) for x in rows if x['cfg']=='LB')&set(int(x['qp'])for x in rows if x['cfg']=='RA'))
  ids.extend(r['i']for r in rows if int(r['qp'])==selected)
 assert len(ids)==8
 return ids
def run(id):
 assert id in picks();x=co[id];u=sources[x['source']];f=Path(u['file'])
 assert u['role']=='bvi'and f.suffix=='.bin' and 'BVI-DVC'in f.parts and sha(f)==x['source'] and u['seq']==x['seq']
 d=store/id;d.mkdir(exist_ok=True);lg=d/'read.log';ready=d/'checked.json'
 if not ready.is_file():
  with lg.open('w')as o:
   subprocess.run([exe,'-b',f,'--SEIDecodedPictureHash=1'],cwd=d,env=dict(os.environ,SIR8_BASE=str(root),SIR8_PICK=id),check=True,stdout=o,stderr=o)
   o.flush();os.fsync(o.fileno())
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',lg.read_text())==u['md5']and sha(f)==x['source']
 a=read(d/'probe.csv');records=read(d/'counts.csv')
 assert len(a)==342 and len(records)==9
 for name in ['probe.csv','counts.csv']:
  with (d/name).open('rb')as h:os.fsync(h.fileno())
 ref,=[r for r in tab7('ptfusion') if r['model']=='one'and r['i']==id]
 assert all(y['hash']==ref['digest']for y in a if y['lane']=='0')
 assert abs(sum(float(y['bits'])for y in a if y['lane']=='0')-float(ref['cost']))<.0001
 ref={'events':ref['n']}
 mark=dict(i=id,frames=x['frames'],events=ref['events'],reset=records[0]['gap'],src=sha(f),app=sha(exe),log=sha(lg),probe=sha(d/'probe.csv'),states=sha(d/'counts.csv'))
 if ready.exists():assert json.loads(ready.read_text())==mark
 else:put(ready,json.dumps(mark))
 assert int(mark['reset'])==0,mark
 print('checked',id,x['cfg'],x['qp'],ref['events'],mark['reset'],flush=True)
 return mark,a,[dict(i=id,**r)for r in records]
if __name__=='__main__':
 if sys.argv[1]=='build':build()
 elif sys.argv[1]=='check':
  assert set(picks())=={x['i']for x in read(root/'path5/tables/context_sources.csv')}
  done=[run(i)for i in picks()];export('context_sources',[q[0]for q in done]);export('context_probes',sum((q[1]for q in done),[]));export('context_states',sum((q[2]for q in done),[]))
 else:run(sys.argv[1])
