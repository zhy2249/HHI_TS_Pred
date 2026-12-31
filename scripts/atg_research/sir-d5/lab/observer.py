from base import *
import shlex
comp=root/'obsbuild';obs=comp/'BviReader'
def sub(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def build():
 comp.mkdir(exist_ok=True)
 origin=q/'HHI';lib=origin/'source/Lib';m0=origin/'build/vscode-r/source'
 for f in ['snapshot.h','trace.h']:shutil.copyfile(p/'e10-st2/lab'/f,comp/f)
 src=lib/'CommonLib/E10Models.inl'
 s="""uint8_t d5key[30];
static inline unsigned d5set(unsigned i,unsigned a){
 if(i>=30||a>63||d5key[i]!=255)std::abort();
 d5key[i]=uint8_t(a);return a;
}
"""+src.read_text()
 s=sub(s,'  const unsigned data=njShared[row][addr & 31];','  d5set(row<30?row:row-30,addr);\n  const unsigned data=njShared[row][addr & 31];')
 s=sub(s,'  unsigned v = joint[table][addr & 31];','''  if(table>=56 && table<156)d5set(table-(table<86?56:table<112?86:table<134?112:134),addr);
  if(table>=171 && table<193)d5set(table-171,addr);
  unsigned v = joint[table][addr & 31];''')
 for arr,base0,n in [('nj3Byte',16,8),('nj3Byte',206,18),('qpOctet',120,10),('qpNibble',210,18)]:
  for i in range(base0,base0+n):
   nib=arr=='qpNibble';left=arr+(f'({i},' if nib else f'[{i}][');right=');' if nib else '];'
   pat=re.escape(left)+r'([^\n;]+)'+re.escape(right)
   s,count=re.subn(pat,lambda m:left+f'd5set({i-base0},'+m[1]+')'+right,s)
   assert count,(left,right)
 write(comp/src.name,s)
 objs=[]
 for name,key in [('Contexts','CommonLib'),('BinDecoder','DecoderLib'),('VLCReader','DecoderLib')]:
  cfg=m0/'Lib'/key/'CMakeFiles'/(key+'.dir')/'flags.make'
  args=sum([shlex.split(l.split(' = ')[1]) for l in cfg.read_text().splitlines() if l.startswith('CXX_')],[])
  f=comp/(name+'.cpp');src=lib/key/f.name;v=src.read_text()
  if name=='VLCReader':
   v=sub(v,'  if (pcSPS->m_e10Mode)\n  {','  CHECK(pcSPS->m_e10Mode, "only Current observations");\n  pcSPS->m_e10Mode=567;\n  if (pcSPS->m_e10Mode)\n  {')
  if name=='BinDecoder':
   v=sub(v,'#include "BinDecoder.h"','''#include "BinDecoder.h"
#include "trace.h"
extern uint8_t d5key[30];
template<class T> static void d5save(unsigned bin,unsigned c,unsigned raw,unsigned candidate,const T&state){
 static const int rem[20]={-1,-1,-1,-1,-1,-1,-1,28,29,-1,-1,30,31,-1,-1,32,33,34,35,36};
 static constexpr unsigned width[20]={30,26,30,26,22,22,10,0,0,22,18,0,0,8,18,0,0,0,0,0};
 int g=e10::families[c],id=e10::fd2::partid(c,unsigned(std::clamp(int(state.a.kind)-1,0,3)));
 if(g==6||g==14)id=20+e10::qTwoTask(g,c);else if(id==20)id=rem[g];
 if(id<0||id>36||candidate>=512)std::abort();
 sttrace::regular(bin,c,raw,state);
 static FILE* out=std::fopen("pred.dat","wb");
 uint8_t rec[33]={uint8_t(candidate),uint8_t(candidate>>8),uint8_t(id)};
 std::memcpy(rec+3,d5key,width[g]);
 if(!out||std::fwrite(rec,3+width[g],1,out)!=1)std::abort();
}''')
   v=sub(v,'  path.start();','  path.start();\n  sttrace::begin();')
   v=sub(v,'  m_bitstream->peekPreviousByte(lastByte);','  sttrace::end();\n  m_bitstream->peekPreviousByte(lastByte);')
   v=sub(v,'  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP','  sttrace::ep(bin,1);\n  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP')
   v=sub(v,'    return decodeAlignedBinsEP(numBins);','    const auto bits=decodeAlignedBinsEP(numBins);sttrace::ep(bits,numBins);return bits;')
   v=sub(v,'  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP','  sttrace::ep(bins,numBins);\n  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP')
   v=sub(v,'  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;','''  CHECK(path.mode!=567,"567 observation required");
  std::memset(d5key,255,sizeof d5key);
  const unsigned candidate=path.run(ctxId,raw,probModel);
  const unsigned row=raw;''')
   v=sub(v,'  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);','  uint32_t lpsRange=probModel.getLPS(m_range);')
   v=sub(v,'  probModel.update(bin);','  d5save(bin,ctxId,raw,candidate,path);\n  probModel.update(bin);')
  write(f,v)
  obj=f.with_suffix('.o');print('compile',name,flush=True)
  subprocess.run(['g++','-I'+str(comp),'-I'+str(lib/key),*args,'-c',f,'-o',obj],check=True);objs.append(str(obj))
 dr=m0/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o')
 args[i+1]=str(obs);args[i:i]=objs;subprocess.run(args,cwd=dr,check=True)
 print('reader',sha(obs),flush=True)
if __name__=='__main__':build()
