from pathlib import Path as P
import os,shutil,re
A=P(__file__).resolve().parents[1]; W=A/'HHI';ref=A/'Current'/'source';S=W/'source'; base=S/'Lib/CommonLib'
lab=A/'lab'; T=A.parent/'atg-tq17/prototype'
def patch(rel, changes):
 src=(ref/rel).read_text()
 for x,y in changes:
  if src.count(x)!=1:raise ValueError((rel,x,src.count(x)))
  src=src.replace(x,y)
 (S/rel).write_text(src)
def post(k,t):return k,k+'\n'+t
def pre(k,t):return k,t+'\n'+k
def guard(s):return '#if JVET_BJUT_TQ18\n'+s+'\n#endif'
def replace(k,t):return k,'#if JVET_BJUT_TQ18\n'+t+'\n#else\n'+k+'\n#endif'
def setup():
 m='#define CABAC_RETRAINED_INIT 1'
 patch('Lib/CommonLib/TypeDef.h',[post(m,'''
// TQ18: 0 retrained Current, 1 B0 implicit MTS, 2 D0 joint basis.
#ifndef JVET_BJUT_TQ18
#define JVET_BJUT_TQ18 0
#endif
#if JVET_BJUT_TQ18 < 0 || JVET_BJUT_TQ18 > 2 || (JVET_BJUT_TQ18 && !CABAC_RETRAINED_INIT)
#error "Invalid TQ18 mode or anchor"
#endif
#if JVET_BJUT_TQ18 == 1
#define TQ18_NAME "TQ18-B0"
#elif JVET_BJUT_TQ18 == 2
#define TQ18_NAME "TQ18-D0"
#else
#define TQ18_NAME "TQ18-Current"
#endif
#define TQ18_MARKER (0xB180U + JVET_BJUT_TQ18)''')])
 for app in ['Encoder','Decoder']:
  patch(f'App/{app}App/{app[:3].lower()}main.cpp',[post('  TsFixedPrediction::announce();','''  std::fprintf(stderr, "EXPERIMENT: %s mode=%d syntax=1\\n", TQ18_NAME, JVET_BJUT_TQ18);''')])
 sw='        switch (SPSExtensionFlagIndex(i))'
 patch('Lib/EncoderLib/VLCWriter.cpp',[post('  // Other SPS extension flags checked here.',guard('  sps_extension_flags[7] = true;')),
  pre(sw,guard('''        if (i == 7)
        {
          xWriteCode(TQ18_MARKER, 16, "tq18_id");
          std::fprintf(stderr, "%s SPS write %04x\\n", TQ18_NAME, TQ18_MARKER);
          continue;
        }'''))])
 patch('Lib/DecoderLib/VLCReader.cpp',[post('  xReadFlag(uiCode, "sps_extension_present_flag");',guard('  CHECK(!uiCode, "Missing TQ18 SPS marker");')),
  pre('    bool bSkipTrailingExtensionBits = false;\n    for (int i = 0; i < NUM_SPS_EXTENSION_FLAGS;', '''#if JVET_BJUT_TQ18
    CHECK(!sps_extension_flags[7], "Missing TQ18 private extension");
#else
    CHECK(sps_extension_flags[7], "Private SPS extension not supported in Current");
#endif'''),
  pre(sw,guard('''        if (i == 7)
        {
          CHECK(bSkipTrailingExtensionBits, "Unknown extension before TQ18");
          xReadCode(16, uiCode, "tq18_id");
          CHECK(uiCode != TQ18_MARKER, "Wrong TQ18 SPS identity");
          std::fprintf(stderr, "%s SPS read %04x\\n", TQ18_NAME, uiCode);
          continue;
        }'''))])
 patch('Lib/EncoderLib/CABACWriter.h',[('  void mts_idx(const TransformUnit &tu, CUCtx &cuCtx);','  void mts_idx(const TransformUnit &tu, CUCtx &cuCtx, bool preEstimate = false);')])
 patch('Lib/EncoderLib/CABACWriter.cpp',[
  pre('void CABACWriter::mts_idx(const TransformUnit &tu, CUCtx &cuCtx)','''#if JVET_BJUT_TQ18
#include "CommonLib/TQ18.h"
#endif'''),
  ('void CABACWriter::mts_idx(const TransformUnit &tu, CUCtx &cuCtx)','void CABACWriter::mts_idx(const TransformUnit &tu, CUCtx &cuCtx, bool preEstimate)'),
  pre('      xWriteTruncBinCode(trIdx, nCands);',guard('''      // The pre-transform candidate sort has no coefficient word yet.
      if (!preEstimate && tq18::eligible(tu))
      {
        const auto info = tq18::summarize(tu);
        const bool intra = CU::isIntra(cu);
        const auto cost = tq18::plan(info, intra, trIdx);
        CHECK(cost.length < 0 || int(info.count(intra)) != nCands, "Unreachable TQ18 MTS candidate");
        if (info.active(intra))
        {
          if (cost.length) m_binEncoder.encodeBinEP(cost.value);
          if (m_binEncoder.isEncoding()) tq18::record(info, intra, trIdx);
          return;
        }
      }'''))])
 patch('Lib/DecoderLib/CABACReader.cpp',[
  pre('void CABACReader::mts_idx(const TransformUnit &tu, CUCtx &cuCtx)',guard('#include "CommonLib/TQ18.h"')) if False else pre('void CABACReader::mts_idx(TransformUnit &tu, CUCtx &cuCtx)',guard('#include "CommonLib/TQ18.h"')),
  pre('      uint32_t val;\n      if (nCands > 1)',guard('''      if (tq18::eligible(tu))
      {
        const auto info = tq18::summarize(tu);
        const bool intra = CU::isIntra(cu);
        CHECK(int(info.count(intra)) != nCands, "Inconsistent TQ18 MTS size");
        if (info.active(intra))
        {
          int slot = int(info.answer(intra));
          if (nCands == 6 && slot >= 2) slot += int(m_binDecoder.decodeBinEP()) * 2;
          CHECK(slot >= nCands, "Invalid TQ18 MTS index");
          tu.mtsIdx[COMP_Y] = MtsType::MTS_1 + slot;
          tq18::record(info, intra, slot);
          return;
        }
      }'''))])
 shutil.copyfile(T/'TQ16RP.h',base/'TQ18Matrices.h')
 z=(T/'TQ17.h').read_text().split('constexpr int recover')[0]
 z=z.replace('#include "TQ16RP.h"','#include "UnitTools.h"\n#include <cstdio>\n#if JVET_BJUT_TQ18 == 2\n#include "TQ18Matrices.h"\n#endif').replace('namespace tq17','namespace tq18').replace('// Standalone numerical index logic. Host must first check explicit MTS eligibility.','// Call after MTS eligibility and transform type checks.')
 (base/'TQ18.h').write_text(z+(lab/'helper.inc').read_text())
if __name__=='__main__':setup()
