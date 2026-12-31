from twentyeight import *
from pack27 import coding
from pack24 import deposit
from make13 import stamp
import numpy as np,shlex
def pack():
 order,ids,_=coding()
 v=np.fromfile(work28/'evolution.i16','<i2').reshape(-1,384,2,9,16)[3].astype(int)
 w=np.fromfile(work28/'heads.i16','<i2').reshape(-1,384,32)[27].astype(int)
 assert abs(w[:,:16]).max()<128 and not w[:,20:].any()
 assert not v[:,:,2:].any()and not (v[:,:,1,:]%16).any()and np.max(abs(v[:,:,1,:]//16))<=128
 body=bytearray(ids[:1362].tobytes())
 for j in order:
  body+=w[j,:16].astype('i1').tobytes()+(w[j,16:20]+[0,64,0,0]).astype('<i2').tobytes()
  for y in (0,1):body+=v[j,y,0].astype('u1').tobytes()+(v[j,y,1]//16).astype('i1').tobytes()
 f=work28/'Raw28.bin';assert len(body)==35154
 deposit(f,body)
 return f
def build(host,name,code,header,model,flags=(),args28='',init=''):
 h=Path(host).resolve();dec=h/'source/Lib/DecoderLib';cfg=h/'build/vscode-r/source';out=work28/name;out.mkdir(exist_ok=True)
 src=(work18/'Wave18/Stage18VLC.cpp').read_text().replace('D6-18','D6-28').replace('0xD694','0x%04X'%code).replace('"Wave18"','"'+name+'"').replace('base=joint EP=on','base=direct EP=batch')
 src=src.replace('#include "frontend.hpp"','namespace stage2{ extern unsigned current; void select(unsigned); }')
 put(out/'RouteVLC.cpp',src)
 odds=(d5/'meta/E10Probability.h').read_text().split('#endif',1)[0]
 put(out/'Ratio28.h',odds+'#endif\n')
 b=(dec/'BinDecoder.cpp').read_text()
 b=b.replace('#include "BinDecoder.h"','''#include "BinDecoder.h"
#define CM_TRAINER 1
#include "Ratio28.h"
#undef CM_TRAINER
#include "'''+header+'''"
namespace stage2{
 unsigned current=0;
 static fwd28::Model model;
 static thread_local fwd28::Carry state;
 void select(unsigned code){
  if(code!='''+hex(code)+'''u|| (current&&current!=code))throw std::runtime_error("D6-28 unexpected code");
  if(!current)model.load("path28/work/'''+model.name+'''",'''+stamp(model)+''');
  current=code;
 }
}''')
 b=b.replace('  path.start();','  path.start();stage2::state.reset();')
 q='  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;'
 assert b.count(q)==1
 b=b.replace(q,'''  const auto& response=stage2::model.get(ctxId);
  const unsigned value=path.run(ctxId,raw,probModel);
  const int left=value>=4096?int(value&65535)-32768:0;
  const int right=value>=4096?int(value>>16)-32768:0;
  const unsigned row=stage2::state.predict(response,raw,left,right'''+args28+''');''')
 b=b.replace('  probModel.update(bin);','  stage2::state.apply(response,bin'+init+');\n  probModel.update(bin);')
 assert b.count('stage2::state.apply')==1
 put(out/'RouteBin.cpp',b)
 inc=['g++','-I'+str(lab28),'-I'+str(lab24),'-I'+str(d5/'meta'),'-I'+str(dec)]
 if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 args=sum([shlex.split(v.split(' = ')[1])for v in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 objs=[work21/'Split21/Ctx.o']
 for part in ['RouteVLC','RouteBin']:
  obj=out/(part+'.o')
  add=['-march=native',*flags]if part=='RouteBin'else []
  subprocess.run(inc+args+add+['-c',out/(part+'.cpp'),'-o',obj],check=True);objs.append(obj)
 dr=cfg/'App/DecoderApp'
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 app=out/('Read'+name);cmd[i+1]=app;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for f in [*objs[1:],app]:
  with f.open('rb')as stream:os.fsync(stream.fileno())
 print(name,sha(app))
if __name__=='__main__':build(sys.argv[1],'Raw28',0xd6f0,'fwd28.hpp',pack())
