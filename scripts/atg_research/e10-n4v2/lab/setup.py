from core import *
base=root.parent/'e10-n65423/HHI/source/Lib';dest=proj/'source/Lib';cm=dest/'CommonLib'
def patch(rel,s):put(dest/rel,s.replace('JVET_BJUT_ATG_NX','JVET_BJUT_ATG_N4').replace('NX-R1','N4-V2').replace('0x7000','0x8f00').replace('nx_r1_id','n4_v2_id'))
def old(rel):return (base/rel).read_text()
def clean(rel):return subprocess.check_output(['git','show','HEAD:source/Lib/'+rel],cwd=proj).decode()
for rel in ('CommonLib/ContextModelling.cpp','CommonLib/SequenceParameterSet.h','EncoderLib/EncLib.cpp','DecoderLib/BinDecoder.h','DecoderLib/BinDecoder.cpp','EncoderLib/BinEncoder.cpp','EncoderLib/BinEncoder.h'):
 patch(rel,old(rel))
rel='CommonLib/TypeDef.h';s=old(rel)
s=s[:s.index('// NX-R1:')]+'''// N4-V2. Last-position prediction only. 0: retrained Current.
// 1..31: high-capacity forest. 32: context-only forest.
// 33..63: additive LUTs (32+mask). 64: context-only LUTs.
// mask: 1 frequency, 2 orientation, 4 other axis, 8 structure, 16 progress.
#ifndef JVET_BJUT_ATG_N4
#define JVET_BJUT_ATG_N4 63
#endif
#if JVET_BJUT_ATG_N4 < 0 || JVET_BJUT_ATG_N4 > 64
#error Unsupported N4 profile
#endif

'''+s[s.index('#ifndef ENABLE_TRACING',s.index('// NX-R1:')):]
patch(rel,s)
rel='DecoderLib/VLCReader.cpp';s=old(rel)
s=s[:s.index('          const auto taskId=pcSPS->nxMode')]+s[s.index('          msg(INFO,"EXPERIMENT NX-R1'):]
patch(rel,s.replace('0x7280','0x8f40').replace('pcSPS->nxMode=931;', 'pcSPS->nxMode=31;'))
rel='EncoderLib/VLCWriter.cpp';patch(rel,old(rel).replace('nxMode>632','nxMode>64'))
for side,u in [('Encoder','Writer'),('Decoder','Reader')]:
 rel=side+'Lib/CABAC'+u
 patch(rel+'.h',old(rel+'.h').replace('m_nx[7]','m_nx'))
 rel+='.cpp'
 a=old(rel);b=clean(rel)
 i=a.index('#if JVET_BJUT_ATG_NX');j=a.index('#endif',i)+7
 macro=a[i:j].replace('m_nTask==task||m_nTask==9','m_nTask').replace('m_nx[task]','m_nx')
 inc='#include "CABAC'+u+'.h"\n'
 b=replace(b,inc,inc+macro)
 i=a.index('#if JVET_BJUT_ATG_NX',a.index('::coding_unit('));j=a.index('#endif',i)+7
 q=a[i:j].replace('nxCode/100','nxCode').replace('nx::setup(m_nx,','nx::setup(&m_nx,')
 t=b.index('{\n',b.index('::coding_unit('))+2
 b=b[:t]+q+b[t:]
 def piece(s):
  i=s.rfind('\n',0,s.index('::last_sig_coeff('))+1
  return s[i:s.index('\n}',i)+2]
 h=piece(a).replace('m_nTask==4||m_nTask==9','m_nTask').replace('m_nx[4]','m_nx')
 patch(rel,replace(b,piece(b),h))
put(cm/'NXApi.h','''#pragma once
#include "NXInput.h"
namespace nx {
void setup(Input*,unsigned,const CodingUnit&,const Partitioner&,const CodingUnit*,const CodingUnit*);
void startLast(Input&,const TransformUnit&,CompID,unsigned,unsigned,unsigned,unsigned);
}
''')
put(cm/'NXInput.h','''#pragma once
#include <cstdint>
namespace nx {
constexpr int D=162;
struct Input {
 uint8_t x[D]{};
 unsigned mode=0,mask=0,kind=0;
 unsigned pos=0,prefix=0,previous=0,steps=0,flags=0;
 unsigned w=0,h=0,mx=0,my=0;
 const CodingUnit *left=nullptr, *above=nullptr;
 bool prepared=false;
};
unsigned predict(Input&,unsigned,unsigned,unsigned,unsigned);
void finish(Input&,unsigned,unsigned,unsigned);
}
'''.replace('namespace nx {','class CodingUnit;\nnamespace nx {').replace('class CodingUnit;', 'struct CodingUnit;'))
# Avoid repeated collection: the same adjacent CUs are available for all last bins in one CU.
for n in ['NXRefs.inl','NXTables.inl','NXForest.inl']:
 f=cm/n
 if f.exists():f.unlink()
put(cm/'NXEngine.inl','''#include "NXApi.h"
namespace nx {
void setup(Input*,unsigned,const CodingUnit&,const Partitioner&,const CodingUnit*,const CodingUnit*){}
void startLast(Input&,const TransformUnit&,CompID,unsigned,unsigned,unsigned,unsigned){}
unsigned predict(Input&,unsigned,unsigned r,unsigned,unsigned){return r;}
void finish(Input&,unsigned,unsigned,unsigned){}
}
''')

