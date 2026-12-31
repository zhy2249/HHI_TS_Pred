from ref import *
for label in ['P1','U1']:
 d=R/label/'HHI'
 name=R/(label+'-final.json')
 plan=jsonfile(name)
 files=['source/Lib/DecoderLib/'+s for s in ['BinDecoder.h','BinDecoder.cpp','CABACReader.cpp']]
 for fn in files:
    path=d/fn
    t=path.read_text()
    if fn.endswith('BinDecoder.h'):
        t=t.replace('class CodingStatisticsClassType;','#include "CommonLib/CodingStatistics.h"').replace('ptype = &type;', 'm_statClass = type;').replace('  const CodingStatisticsClassType *ptype;', '''  // Keep a copy; many callers create temporary statistics objects on the stack.
  CodingStatisticsClassType m_statClass {STATS__CABAC_BITS__OTHER};''')
    if fn.endswith('BinDecoder.cpp'):t=t.replace('*ptype','m_statClass')
    if fn.endswith('CABACReader.cpp'):
        match='void CABACReader::lfCccm(CodingStructure &cs, const uint32_t ctuRsAddr)\n{'
        if match+'\n  RExt__'not in t:t=t.replace(match,match+'\n  RExt__DECODER_DEBUG_BIT_STATISTICS_CREATE_SET(STATS__CABAC_BITS__OTHER);')
    if path.read_text()!=t:path.write_text(t)
    plan['sha'][fn]=sha(path)
 plan['analyser_files']=files;name.write_text(json.dumps(plan,indent=2))
