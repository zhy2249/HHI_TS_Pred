from core import *
def spatial(s,observer):
 x=s[:s.index('// One byte per 4x4 luma support.')]
 x=replace(x,'  if(p.mode!=2 && p.mode!=3) return;','  if(!(ST2MASK(p)&10))return;')
 x=replace(x,'inline void contact(Evidence &e,','inline void contact(unsigned stmask,Evidence &e,')
 x=replace(x,'    if (profile==3) {','    if(stmask&8){')
 x=replace(x,'    } else {\n    if (perp<thick)','    }\n    if(stmask&2){\n    if (perp<thick)')
 x=replace(x,'inline void readNeighbours(Evidence &e,','inline void readNeighbours(unsigned stmask,Evidence &e,')
 x=replace(x,'  if(profile==2) {','  if(stmask&2) {')
 x=replace(x,'  contact(e,0,l,cs,part);contact(e,1,u,cs,part);','  contact(stmask,e,0,l,cs,part);contact(stmask,e,1,u,cs,part);')
 x=x.replace('if(!(ST2MASK(p)&10))return;', 'if(!((p.mode/32)&10))return;' if not observer else '')
 x+='''
void capture(const CodingUnit&){}
void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
               const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above)
{
  const unsigned stmask=MASK_VALUE;
  splitView(s,cs,part,canSpl,left,above);
  s.evidence={};
  if(stmask&10)readNeighbours(stmask,s.evidence,left,above,cs,part);
}
}
#endif
'''.replace('MASK_VALUE','15u' if observer else 's.mode/32')
 return x
def observer():
 base=root/'builds/obs';base.mkdir(exist_ok=True,parents=True)
 objects=[]
 for prog in ['ContextModelling','BinDecoder','VLCReader']:
  lib='CommonLib' if prog=='ContextModelling' else 'DecoderLib'
  src=stock/'source/Lib'/lib/(prog+'.cpp');x=src.read_text()
  if prog=='ContextModelling':x=spatial(x,True)
  elif prog=='BinDecoder':
   x=replace(x,'#include "BinDecoder.h"','#include "BinDecoder.h"\n#include "trace.h"')
   x=replace(x,'  path.start();','  path.start();\n  sttrace::begin();')
   x=replace(x,'  m_bitstream->peekPreviousByte(lastByte);','  sttrace::end();\n  m_bitstream->peekPreviousByte(lastByte);')
   x=replace(x,'  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP','  sttrace::ep(bin,1);\n  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP')
   x=replace(x,'    return decodeAlignedBinsEP(numBins);','    const auto bits=decodeAlignedBinsEP(numBins);sttrace::ep(bits,numBins);return bits;')
   x=replace(x,'  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP','  sttrace::ep(bins,numBins);\n  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP')
   x=replace(x,'  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;','  const unsigned row=raw;')
   x=replace(x,'  probModel.update(bin);','  sttrace::regular(bin,ctxId,raw,path);\n  probModel.update(bin);')
   x=replace(x,'  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);','  uint32_t lpsRange=probModel.getLPS(m_range);')
  else:
   x=replace(x,'  if (pcSPS->m_e10Mode)\n  {','  CHECK(pcSPS->m_e10Mode,"Current input required");\n  pcSPS->m_e10Mode=8;\n  msg(INFO,"ST2 observer r1\\n");\n  if(false)\n  {')
  f=base/src.name;put(f,x);o=f.with_suffix('.o');build_obj(stock,f,lib,o,['-I'+str(lab)]);objects.append(o)
 link(stock,'DecoderApp',objects,root/'bin/TraceReader')
 log('capture binary',sha(root/'bin/TraceReader'))
if __name__=='__main__':observer()
