from core import *
def build(prog):
 lib='CommonLib'if prog=='Contexts'else 'DecoderLib'
 src=stock/'source/Lib'/lib/(prog+'.cpp')
 x=src.read_text()
 if prog=='Contexts':
  x=replace(x,'#include "E10Models.inl"','#include "extract.inl"')
 elif prog=='BinDecoder':
  x=replace(x,'#include "BinDecoder.h"','#include "BinDecoder.h"\n#include "trace.h"')
  x=replace(x,'  path.start();','  path.start();\n  sttrace::begin();')
  x=replace(x,'  m_bitstream->peekPreviousByte(lastByte);','  sttrace::end();\n  m_bitstream->peekPreviousByte(lastByte);')
  x=replace(x,'  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP','  sttrace::ep(bin,1);\n  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP')
  x=replace(x,'    return decodeAlignedBinsEP(numBins);','    const auto bits=decodeAlignedBinsEP(numBins);sttrace::ep(bits,numBins);return bits;')
  x=replace(x,'  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP','  sttrace::ep(bins,numBins);\n  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP')
  x=replace(x,'''  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;
  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);''','''  path.additive(e10::families[ctxId],ctxId,raw,probModel);
  const unsigned row=raw;
  uint32_t lpsRange=probModel.getLPS(m_range);''')
  x=replace(x,'  probModel.update(bin);','  sttrace::regular(bin);\n  probModel.update(bin);')
 else:
  x=replace(x,'  if (pcSPS->m_e10Mode)\n  {','  CHECK(pcSPS->m_e10Mode,"ST1 archive observer requires Current");\n  pcSPS->m_e10Mode=e10::profile;\n  if (pcSPS->m_e10Mode)\n  {')
 path=root/'builds/capture'/(prog+'.cpp');put(path,x)
 build_obj(stock,path,lib,path.with_suffix('.o'),['-I'+str(lab)])
 return path.with_suffix('.o')
with cf.ThreadPoolExecutor(3)as workers:objects=list(workers.map(build,['Contexts','BinDecoder','VLCReader']))
link(stock,'DecoderApp',objects,root/'bin/TraceReader')
log('build',sha(root/'bin/TraceReader'))
