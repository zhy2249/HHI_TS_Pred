from sample import *
import shlex
def compile_src(repo,src,lib,out,extras=()):
 prefix='build/vscode-r'if (repo/'build/vscode-r').is_dir()else'build'
 flags=(repo/f'{prefix}/source/Lib/{lib}/CMakeFiles/{lib}.dir/flags.make').read_text()
 opts=[a for l in flags.splitlines()if re.match('CXX_(DEFINES|INCLUDES|FLAGS) = ',l)for a in shlex.split(l.split(' = ')[1])]
 subprocess.run(['g++',*extras,'-I'+str(src.parent),'-I'+str(R),'-I'+str(repo/'source/Lib'/lib),*opts,'-c',src,'-o',out],check=True)
def link(repo,app,objects,dest):
 w=repo/('build/vscode-r'if (repo/'build/vscode-r').is_dir()else'build')/('source/App/'+app)
 cmd=shlex.split((w/('CMakeFiles/'+app+'.dir/link.txt')).read_text())
 cmd[cmd.index('-o')+1]=str(dest);cmd[cmd.index('-o'):cmd.index('-o')]=[str(x)for x in objects]
 subprocess.run(cmd,check=True,cwd=w)
def mod(f,template):
 x=f
 if template=='bin':
    x=replace_one(x,'#include "BinDecoder.h"','#include "BinDecoder.h"\n#include "inline_capture.h"')
    x=replace_one(x,'  path.start();','  path.start();\n  mixlab::begin();')
    x=replace_one(x,'  m_bitstream->peekPreviousByte(lastByte);','  mixlab::end();\n  m_bitstream->peekPreviousByte(lastByte);')
    x=replace_one(x,'  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP','  mixlab::ep(bin,1);\n  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP')
    x=replace_one(x,'    return decodeAlignedBinsEP(numBins);','    const auto bits=decodeAlignedBinsEP(numBins);mixlab::ep(bits,numBins);return bits;')
    x=replace_one(x,'  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP','  mixlab::ep(bins,numBins);\n  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP')
    x=replace_one(x,'''  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;
  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);''','''  mixlab::t.n=0;
  const unsigned requested = path.mode ? path.run(ctxId, raw, probModel) : raw;
  const unsigned row=raw;
  uint32_t lpsRange=probModel.getLPS(m_range);''')
    x=replace_one(x,'  probModel.update(bin);','''#if JVET_BJUT_ATG_E10 == 2
  mixlab::observe(raw,requested,bin,ctxId,nullptr);
#else
  mixlab::observe(raw,requested,bin,ctxId,path.texture9);
#endif
  probModel.update(bin);''')
    x=replace_one(x,'path.advance(ctxId, raw, row, bin);','path.advance(ctxId, raw, requested, bin);')
 elif template=='sps':
    x=replace_one(x,'  if (pcSPS->m_e10Mode)\n  {','  CHECK(pcSPS->m_e10Mode,"probe requires base stream");\n  pcSPS->m_e10Mode=e10::profile;\n  if (pcSPS->m_e10Mode)\n  {')
 elif template=='tables':
    x='#include "hooks.h"\n'+x
    x,n=re.subn(r'(delta \+= weights\[\d+\]\[)(.+?)(\];)',r'\1mixlab::hit(\2)\3',x);assert n==151,n
    x=replace_one(x,'std::clamp(48 + delta, 0, 96)','std::clamp(48 + mixlab::record(delta), 0, 96)')
    x=replace_one(x,'unsigned v = joint[table][addr & 31];','mixlab::hit(addr);\n  unsigned v = joint[table][addr & 31];')
    x,n=re.subn(r'(d\d \+= fullScore\[\d+\]\[)(.+?)(\];)',r'\1mixlab::hit(\2)\3',x);assert n>0
    x=replace_one(x,'std::clamp(delta + 194, 0, 384)','std::clamp(mixlab::record(delta) + 194, 0, 384)')
 return x
def observer(m,name,origin,dump):
 repo=R/name;wd=R/'probe'/name
 wd.mkdir(exist_ok=True,parents=True)
 while not (repo/'bin/release/DecoderApp').is_file():time.sleep(3)
 def build(c):
    lib='CommonLib' if c.startswith('Context')else'DecoderLib'
    src=repo/'source/Lib'/lib/(c+'.cpp')
    x=src.read_text();dest=wd/(c+'.cpp')
    if c=='ContextModelling':x=unified(x)
    if c=='Contexts':put(wd/'E10Models.inl',mod((src.parent/'E10Models.inl').read_text(),'tables'))
    if c=='BinDecoder':x=mod(x,'bin')
    if c=='VLCReader':x=mod(x,'sps')
    put(dest,x)
    compile_src(repo,dest,lib,dest.with_suffix('.o'))
    return dest.with_suffix('.o')
 a=[build('VLCReader'),build('BinDecoder')]
 if dump:a+=[build('Contexts')]
 link(repo,'DecoderApp',a,wd/'Original')
 if dump:link(repo,'DecoderApp',a+[build('ContextModelling')],wd/'Unified')
 print('built',name,flush=True)
if __name__=='__main__':
 for mode in sys.argv[1:]:
    observer(int(mode[-1]),mode,'',mode in ['old1','old3'])
