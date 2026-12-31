from prepare import *
common=lib/'CommonLib'
m1=Path(os.environ['AB'])/'HHI/source/Lib/CommonLib'
src=(m1/'ContextModelling.cpp').read_text()
hdr=(m1/'Contexts.h').read_text()
a=hdr.index('struct TemporalPair')
pre=hdr[a:hdr.index('\n};',a)+3]+'\n'+src[src.index('static TemporalPair selectReferences'):src.index('inline void query6(')]
(common/'N1Refs.inl').write_text(pre)
p=common/'N1Input.h';p.write_text(p.read_text().replace('uint8_t x[D];unsigned mode;','mutable uint8_t x[D]; unsigned mode; unsigned active;'))
(common/'N1API.h').write_text('''#pragma once
#include "N1Input.h"
namespace n1 {
void gather(Input&,const CodingStructure&,const Partitioner&,const bool*,const CodingUnit*,const CodingUnit*);
void stamp(const CodingUnit&);
}
''')
for a in ('Encoder','Decoder'):
 enc=a=='Encoder'
 p=lib/(a+'Lib/CABAC'+('Writer' if enc else 'Reader')+'.cpp')
 t=p.read_text()
 pos=t.index('void CABACWriter::split_cu_mode' if enc else 'PartSplit CABACReader::split_cu_mode')
 end=t.index('\n}',pos)+2
 h='''#if JVET_BJUT_ATG_N1
#include "CommonLib/N1API.h"
#endif
'''
 t0=t[:pos]
 idx=t0.index('  coding_unit(cu, partitioner, cuCtx);')+len('  coding_unit(cu, partitioner, cuCtx);')
 cond='m_binEncoder.isEncoding() && 'if enc else ''
 t0=t0[:idx]+'''
#if JVET_BJUT_ATG_N1
  if ('''+cond+'''(cs.sps->n1Mode & 20u)) n1::stamp(cu);
#endif
'''+t0[idx:]
 t0=h.join([t0[:t0.index('  coding_unit(cu, partitioner, cuCtx);')],t0[t0.index('  coding_unit(cu, partitioner, cuCtx);'):]])if False else t0
 seg=t[pos:end]
 seg=seg.replace('m_binEncoder.encodeBin(' if enc else 'm_binDecoder.decodeBin(','n1bin(')
 key='  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };'
 code='''
#if JVET_BJUT_ATG_N1
  n1::Input nv;
  nv.mode = '''+('m_binEncoder.isEncoding() ? cs.sps->n1Mode : 0;' if enc else 'cs.sps->n1Mode;')+'''
  bool n1Ready = false;
  auto n1bin = [&]('''+('unsigned bit, ' if enc else '')+'''unsigned id) {
    if (!nv.mode) return '''+('m_binEncoder.encodeBin(bit, id);' if enc else 'm_binDecoder.decodeBin(id);')+'''
    if (!n1Ready)
    {
      const unsigned ch = to_underlying(partitioner.chType);
      n1::gather(nv, cs, partitioner, canSpl, cuRestrictedLeft[ch], cuRestrictedAbove[ch]);
      n1Ready = true;
    }
    return '''+('static_cast<BinEncoder_Std&>(m_binEncoder).encodeN1(bit, id, nv);' if enc else 'static_cast<BinDecoder_Std&>(m_binDecoder).decodeN1(id, nv);')+'''
  };
#else
  auto n1bin = [&]('''+('unsigned bit, unsigned id) { return m_binEncoder.encodeBin(bit, id); };' if enc else 'unsigned id) { return m_binDecoder.decodeBin(id); };')+'''
#endif'''
 seg=replace(seg,key,key+code)
 t=t0+seg+t[end:]
 first=t.index('#include "' + ('CABACWriter.h' if enc else 'CABACReader.h')+'"')
 e=t.index('\n',first)
 t=t[:e+1]+h+t[e+1:]
 p.write_text(t)
p=lib/'DecoderLib/VLCReader.cpp'
t=p.read_text();i=t.index('  xReadFlag(uiCode, "sps_extension_present_flag");');e=t.index('  xReadRbspTrailingBits();',i)
t=t[:e]+'''#if defined(N1_CAPTURE) && JVET_BJUT_ATG_N1
  CHECK(pcSPS->n1Mode,"capture requires Current");
  pcSPS->n1Mode=31;
#endif
'''+t[e:]
p.write_text(t)
with (common/'ContextModelling.cpp').open('a')as f:f.write('''

#if JVET_BJUT_ATG_N1
#include "N1Engine.inl"
#endif
''')
