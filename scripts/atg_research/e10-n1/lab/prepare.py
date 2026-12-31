from pathlib import Path
import os,shutil
root=Path(__file__).resolve().parents[1]; base=root/'HHI';lib=base/'source/Lib'
def replace(s,a,b):
 assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
def edit(p,k,v):
 f=lib/p;x=f.read_text();f.write_text(replace(x,k,v))
def prepend(p,k,a):edit(p,k,a+'\n'+k)
def patch():
 shutil.copy2(root.parent/'e10-ma1/builds/3/Makefile',base/'Makefile')
 prepend('CommonLib/TypeDef.h','#ifndef ENABLE_TRACING','''// N1-R1: 0 = retrained Current. 1/2/4/8/16 = S/P/R/V/J. 32 = common control.
#ifndef JVET_BJUT_ATG_N1
#define JVET_BJUT_ATG_N1 31
#endif
#if JVET_BJUT_ATG_N1 < 0 || JVET_BJUT_ATG_N1 > 32
#error Unsupported N1 profile
#endif
''')
 prepend('CommonLib/SequenceParameterSet.h','  bool m_tempPartPredEnabledFlag { false };','''#if JVET_BJUT_ATG_N1
  unsigned n1Mode { JVET_BJUT_ATG_N1 };
#endif''')
 prepend('CommonLib/Picture.h','  Picture();','''#if JVET_BJUT_ATG_N1
  std::vector<uint8_t> n1Grid;
  int n1Poc = -2147483647;
  int n1Stride = 0;
#endif''')
 for side in ('Encoder','Decoder'):
  enc=side=='Encoder';name='Bin'+side;sub=side+'Lib/'+name
  key='  void encodeBin(unsigned bin, unsigned ctxId);' if enc else '  unsigned decodeBin(unsigned ctxId);'
  p=lib/(sub+'.h')
  t=p.read_text();idx=t.index('class BinEncIf' if enc else 'class BinDecoderBase')
  t=t[:idx]+'#if JVET_BJUT_ATG_N1\nnamespace n1 { struct Input; }\n#endif\n'+t[idx:]
  t=replace(t,key,key+'\n#if JVET_BJUT_ATG_N1\n  '+('void encodeN1(unsigned bin, 'if enc else 'unsigned decodeN1(')+'unsigned ctxId, const n1::Input &v);\n#endif')
  p.write_text(t)
  p=lib/(sub+'.cpp');t=p.read_text();idx=t.index('template<class BinProbModel> '+('void TBinEncoder<BinProbModel>::encodeBin(' if enc else 'unsigned TBinDecoder<BinProbModel>::decodeBin('));end=t.index('\n}',idx)+2
  u=t[idx:end].replace('encodeBin(','encodeN1(').replace('decodeBin(','decodeN1(').replace('unsigned ctxId)','unsigned ctxId, const n1::Input &v)')
  u=replace(u,'BinProbModel &probModel = m_ctx[ctxId];','''BinProbModel &probModel = m_ctx[ctxId];
  const unsigned raw=probModel.state()>>6;
  const unsigned row=n1::predict(v,ctxId,raw);''')
  u=u.replace('probModel.getLPS(m_range)','1 + ((m_range * std::min(row,511u-row)) >> 9)').replace('probModel.mps()','(row>>8)')
  if not enc:u=u.replace('  probModel.update(bin);','''#if defined(N1_CAPTURE)
  n1::record(v,ctxId,raw,bin);
#endif
  probModel.update(bin);''')
  t=t[:end]+'\n#if JVET_BJUT_ATG_N1\n#include "CommonLib/N1Input.h"\n'+u+'\n#endif\n'+t[end:];p.write_text(t)
  p=lib/(side+'Lib/VLC'+('Writer' if enc else 'Reader')+'.cpp')
  s=p.read_text()
  if enc:
   key='  // Other SPS extension flags checked here.'
   s=replace(s,key,key+'''
#if JVET_BJUT_ATG_N1
  sps_extension_flags[7] = pcSPS->n1Mode != 0;
#endif''')
   more='''#if JVET_BJUT_ATG_N1
        if(i==7){
          CHECK(pcSPS->n1Mode>32,"Invalid N1 encoder");
          xWriteCode(0x6e00 + pcSPS->n1Mode,16,"n1_r1_id");
          msg(INFO,"EXPERIMENT N1-R1 mask=%u SPS=0x%04x\\n",pcSPS->n1Mode,0x6e00+pcSPS->n1Mode);
          continue;
        }
#endif'''
  else:
   key='  xReadFlag(uiCode, "sps_extension_present_flag");'
   s=replace(s,key,'''#if JVET_BJUT_ATG_N1
  pcSPS->n1Mode=0;
#endif
'''+key)
   more='''        if(i==7){
#if JVET_BJUT_ATG_N1
          CHECK(bSkipTrailingExtensionBits,"Ambiguous N1 extension");
          xReadCode(16,uiCode,"n1_r1_id");
          CHECK(uiCode<=0x6e00 || uiCode>0x6e20,"Invalid N1-R1 identity");
          pcSPS->n1Mode=uiCode-0x6e00;
          msg(INFO,"EXPERIMENT N1-R1 mask=%u SPS=0x%04x\\n",pcSPS->n1Mode,uiCode);
          continue;
#else
          THROW("N1-R1 disabled");
#endif
        }'''
  i=s.index('        switch (SPSExtensionFlagIndex(i))',s.index(key))
  s=s[:i]+more+'\n'+s[i:];p.write_text(s)
if __name__=='__main__':patch()
