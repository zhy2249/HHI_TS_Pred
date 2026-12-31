from thirtythree import *
import shlex
cases={
 'Route':(1,0,0,0),
 'Fold':(0,1,0,0),
 'Joint':(1,1,0,0),
 'Pair':(1,1,1,0),
 'Scan':(1,1,0,1)
}
def gen():
 h=(lab30/'wire30.hpp').read_text()
 a=h.replace('namespace united30','namespace fused33')
 a=a.replace('   auto coeff=_mm_slli_epi16(read8(m.temporal[Free?index:role]),7);\n   auto term=_mm_mulhrs_epi16(coeff,_mm_slli_epi16(F,2));','''   auto gamma=read8(m.temporal[Free?index:role]);
   __m128i term;
   if constexpr(Bits==4)term=_mm_mullo_epi16(gamma,_mm_srai_epi16(F,6));
   else term=_mm_mulhrs_epi16(_mm_slli_epi16(gamma,7),_mm_slli_epi16(F,2));''')
 a=a.replace('auto x=_mm_setr_epi16(64,s,c,(raw>>1)-128,quality-32,(w+ht-8)*8,(w-ht)*8,(depth-3)*16);','''auto x=_mm_setr_epi16(64,s,c,(raw>>1)-128,quality-32,(w+ht-8)*8,(w-ht)*8,(depth-3)*16);''')
 a=a.replace('  int out=step28::row(raw,score);','  int out=step28::row(raw,score);')
 put(lab33/'fold33.hpp',a)
def pathof(label,setting):return work33/(label+'_'+setting)
def app(label,setting):return pathof(label,setting)/('Read'+label)
def opts(host,which):
 h=Path(host).resolve();src=h/'source/Lib'/which;cfg=h/'build/vscode-r/source'
 args=['g++','-I'+str(lab33),'-I'+str(lab30),'-I'+str(lab29),'-I'+str(lab28),'-I'+str(lab24),'-I'+str(d5/'meta'),'-I'+str(src)]
 if os.getenv('D6_BUILD_PATH'):args+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 args+=sum([shlex.split(v.split(' = ')[1])for v in (cfg/f'Lib/{which}/CMakeFiles/{which}.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 assert '-march=native'not in args and '-msse4.1'in args
 return args
def link(host,objects,output):
 dr=Path(host).resolve()/'build/vscode-r/source/App/DecoderApp'
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o');cmd[i+1]=output;cmd[i:i]=objects
 subprocess.run(cmd,cwd=dr,check=True)
 for f in [*objects,output]:
  with f.open('rb')as stream:os.fsync(stream.fileno())
def make(host,label,setting):
 mode=cases[setting]
 src=work30/label;out=pathof(label,setting);out.mkdir(exist_ok=True)
 body=(src/'RouteBin.cpp').read_text()
 put(out/'Ratio28.h',(src/'Ratio28.h').read_text())
 if mode[0]:
  body=body.replace('#include "BinDecoder.h"','#include "BinDecoder.h"\n#include "route33.hpp"')
  i=body.index('  const unsigned g=e10::families[ctxId];');j=body.index('  const int quality=',i)
  body=body[:i]+'''  unsigned role;
  decltype(stage2::state)::Temporary temp;
  const unsigned value=choice33::score(path,ctxId,raw,probModel,role);
  const int left=int(value&65535)-32768;
  const int right=int(value>>16)-32768;
'''+body[j:]
  body=body.replace('  if (path.mode) path.advance(ctxId, raw, row, bin);','  path.memory.observe(ctxId,raw,bin);')
 if mode[1]:
  body=body.replace('wire30.hpp','fold33.hpp').replace('united30::','fused33::')
 if mode[2]:body=body.replace('stage2::state.predict(temp','stage2::state.predict<1>(temp')
 if mode[3]:
  body=body.replace('stage2::state.predict(temp','stage2::state.predict<1>(temp')
  body=body.replace('  const unsigned row=stage2::state.predict<1>(temp','  const unsigned row=stage2::state.predict<0>(temp')
  body=body.replace('choice33::score(path,ctxId,raw,probModel,role);','choice33::byRange(path,ctxId,raw,probModel,role);')
 assert body.count('stage2::state.commit')==1
 put(out/'RouteBin.cpp',body)
 obj=out/'RouteBin.o'
 subprocess.run(opts(host,'DecoderLib')+['-c',out/'RouteBin.cpp','-o',obj],check=True)
 link(host,[work21/'Split21/Ctx.o',src/'RouteVLC.o',obj],app(label,setting))
 print(label,setting,sha(app(label,setting)),flush=True)
if __name__=='__main__':
 h=Path(sys.argv[1]);label=sys.argv[2];gen()
 for setting in sys.argv[3:]:make(h,label,setting)
