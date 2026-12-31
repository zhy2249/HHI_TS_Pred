from common import *
import shlex
from sign_reader import lib,cm
frozen=dist/'frozen.json'
legacy=d5/'speed/build'
def replace(x,a,b):
 assert x.count(a)==1,(a,x.count(a));return x.replace(a,b)
def stamp(name):
 f=wk/(name+'.dat')
 assert sha(f)==json.loads(frozen.read_text())['basis'][str(f.relative_to(root))]
 h=0
 for v in f.read_bytes():h=(h*65599+v)&((1<<64)-1)
 return str(h)+'ULL'
def ccfile(tag,body):
 f=wk/(tag+'.cpp');put(f,body)
 flags=(cm/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
 opt=sum([shlex.split(t.split(' = ')[1])for t in flags.splitlines()if t.startswith('CXX_')],[])
 o=f.with_suffix('.o');subprocess.run(['g++','-I'+str(srcdir),'-I'+str(lab),'-I'+str(lib/'DecoderLib'),*opt,'-c',f,'-o',o],check=True)
 return str(o)
def link(objects,name):
 dr=cm/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o');args[i+1]=str(wk/name);args[i:i]=objects
 subprocess.run(args,cwd=dr,check=True)
 with (wk/name).open('rb')as h:os.fsync(h.fileno())
 print(name,sha(wk/name),flush=True)
def live():
 kernel=wk/'kernel.o'
 subprocess.run(['g++','-O3','-march=native','-std=c++17','-I'+str(lab),'-I'+str(srcdir),'-DF8_CHECK='+stamp('Flux_8'),'-DM4_CHECK='+stamp('Mix_4'),'-c',srcdir/'decoder.cpp','-o',kernel],check=True)
 # Only the tag calls for the original semantics are reused. No observations are written by this CABACReader.
 obj=[str(kernel),ccfile('TagReader',(work/'CABACReader.cpp').read_text())]
 z=(legacy/'VLCReader.cpp').read_text().replace('#include "api.hpp"','#include "frontend.hpp"')
 z=replace(z,'(uiCode!=0xD5A4&&uiCode!=0xD5D4)','(uiCode!=0xD638&&uiCode!=0xD634)')
 z=replace(z,'startModel(uiCode);','stage2::select(uiCode);')
 z=replace(z,'d5Direct?"D4":"A4",d5Direct?0xD5D4:0xD5A4','stage2::current==0xD638?"Flux8":"Mix4",stage2::current')
 z=z.replace('SIR-D5','SIR-D6-02').replace('D5-R1 signal','D6-02 signal')
 o=ccfile('StageVLC',z)
 t=(legacy/'BinDecoder.cpp').read_text().replace('#include "api.hpp"','#include "frontend.hpp"')
 t=t.replace('commitBit(bin)','stage2::commit(bin)').replace('resetModel();','stage2::reset();').replace('projectEp()','stage2::bypass()')
 t=t.replace('  std::memset(d5key,255,sizeof d5key);\n','')
 t=replace(t,'(!d5Direct||g<7||g==9||g==10||g==13||g==14)?path.run(ctxId,raw,probModel):raw','path.run(ctxId,raw,probModel)')
 t=replace(t,'projectOne(ctxId,raw,orig,id,snap,d5key)','stage2::regular(ctxId,raw,orig,id,snap,path.a.kind,path.spectra[2],path.spectra[3])')
 t=replace(t,' unsigned out=0;\n for(unsigned i=0;i<numBins;i++)out=(out<<1)|decodeBinEP();',''' unsigned out=0;
 stage2::width=numBins;stage2::offset=0;
 for(unsigned i=0;i<numBins;i++)out=(out<<1)|decodeBinEP();
 stage2::width=1;stage2::offset=0;if(!numBins)origin6::address=0;''')
 t=replace(t,'      codeWord = decodeBinEP();','      origin6::rice=goRicePar;origin6::ri=prefix-1;origin6::part=1;\n      codeWord = decodeBinEP();')
 t=replace(t,'  return offset + decodeBinsEP(length);','  origin6::part=2;origin6::ri=prefix;\n  unsigned word=offset+decodeBinsEP(length);origin6::part=origin6::ri=origin6::rice=0;return word;')
 link(obj+[o,ccfile('StageBin',t)],'ReadD6')
def observe():
 z=(work/'VLCReader.cpp').read_text();z='#include "frontend.hpp"\n'+z
 z=replace(z,'pcSPS->m_e10Mode=567;','stage2::select(0xD638);pcSPS->m_e10Mode=567;')
 o=ccfile('LiveVLC',z)
 t=(work/'BinDecoder.cpp').read_text().replace('#include "provider.hpp"','#include "frontend.hpp"')
 ext='''namespace check6 {
 static uint64_t n=0,sum=0;
 static void feed(unsigned row,unsigned value){
  sum=sum*11400714819323198485ULL+row;n++;stage2::commit(value);
 }
 static void ep(unsigned word,unsigned n){
  stage2::width=n;stage2::offset=0;
  for(unsigned j=0;j<n;j++)feed(stage2::bypass(),(word>>(n-1-j))&1u);
  stage2::width=1;stage2::offset=0;if(!n)origin6::address=0;
 }
}
'''
 t=t.replace('#include "frontend.hpp"','#include "frontend.hpp"\n'+ext)
 t=replace(t,'  path.start();','  path.start();stage2::reset();')
 t=replace(t,'  m_bitstream->peekPreviousByte(lastByte);','  std::printf("D6O %llu %llu\\n",(unsigned long long)check6::n,(unsigned long long)check6::sum);\\n  m_bitstream->peekPreviousByte(lastByte);'.replace(';\\n  m_bitstream',';\n  m_bitstream'))
 t=t.replace('origin6::ep(','check6::ep(')
 t=replace(t,'  origin6::regular(ctxId,bin,raw,side,path,probModel);','''  static constexpr int rem[20]={-1,-1,-1,-1,-1,-1,-1,28,29,-1,-1,30,31,-1,-1,32,33,34,35,36};
  const unsigned g=e10::families[ctxId];
  int id=e10::fd2::partid(ctxId,unsigned(std::clamp(int(path.a.kind)-1,0,3)));
  if(g==6||g==14)id=20+e10::qTwoTask(g,ctxId);else if(id==20)id=rem[g];
  st2::Snapshot snap;st2::snapshot(snap,path,15);
  unsigned nxt=stage2::regular(ctxId,raw,side,id,snap,path.a.kind,path.spectra[2],path.spectra[3]);
  check6::feed(nxt,bin);''')
 link([str(wk/'kernel.o'),str(wk/'TagReader.o'),o,ccfile('LiveBin',t)],'ObserveD6')
if __name__=='__main__':live();observe()
