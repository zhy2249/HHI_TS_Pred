from start import *
def hook(text):return '#if defined(CM_COLLECT)\n'+text+'\n#endif\n'
p=M.parent/'DecoderLib/BinDecoder.cpp'
s=read(p)
s=replace(s,'#include "BinDecoder.h"','#include "BinDecoder.h"\n'+hook('#include "Capture.h"'))
s=replace(s,'  path.start();','  path.start();\n'+hook('  cabacmodel::start(m_bitstream->getByteLocation());').rstrip())
s=replace(s,'  m_bitstream->peekPreviousByte(lastByte);','  m_bitstream->peekPreviousByte(lastByte);\n'+hook('  cabacmodel::finish(m_bitstream->getByteLocation());').rstrip())
for fn,count in [('decodeBinEP()','1'),('decodeBinsEP(unsigned numBins)','numBins')]:
 k='unsigned BinDecoderBase::'+fn+'\n{'
 s=replace(s,k,k+'\n'+hook('  cabacmodel::bypass('+count+');').rstrip())
s=replace(s,'  m_range = 256;\n}',hook('  cabacmodel::align();')+'  m_range = 256;\n}')
s=replace(s,'    return 0;\n  }\n}\n\nvoid BinDecoderBase::align()',hook('    cabacmodel::nonterminal();')+'    return 0;\n  }\n}\n\nvoid BinDecoderBase::align()')
old='''  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;
  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);'''
s=replace(s,old,'''#if defined(CM_COLLECT)
  // Advance the selected predictor in shadow. Arithmetic decoding stays on Current.
  const unsigned requested = path.run(ctxId, raw, probModel);
  const unsigned row = raw;
  uint32_t lpsRange = probModel.getLPS(m_range);
#else
'''+old+'\n#endif')
s=replace(s,'''#if JVET_BJUT_ATG_E10 >= 2
  if (path.mode) path.advance(ctxId, raw, row, bin);
#endif''','''#if defined(CM_COLLECT)
#if JVET_BJUT_ATG_E10 == 2
  cabacmodel::regular(raw, requested, bin, path.slot);
#else
  cabacmodel::regular(raw, requested, bin, -1);
#endif
#if JVET_BJUT_ATG_E10 >= 2
  path.advance(ctxId, raw, requested, bin);
#endif
#elif JVET_BJUT_ATG_E10 >= 2
  if (path.mode) path.advance(ctxId, raw, row, bin);
#endif''')
save(p,s)
p=M.parent/'DecoderLib/CABACReader.cpp'
s=read(p)
s=replace(s,'  m_binDecoder.setPathMode(slice.m_sps->m_e10Mode);','''#if defined(CM_COLLECT)
  CHECK(slice.m_sps->m_e10Mode, "CabacModelCollect requires a retrained Current stream");
  m_binDecoder.setPathMode(e10::profile);
#else
  m_binDecoder.setPathMode(slice.m_sps->m_e10Mode);
#endif''')
save(p,s)
