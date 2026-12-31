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
 prepend('CommonLib/TypeDef.h','#ifndef ENABLE_TRACING','''// NX-R1: 0 = retrained Current. 100*task + subset. 32 = common control.
#ifndef JVET_BJUT_ATG_NX
#define JVET_BJUT_ATG_NX 631
#endif
#if JVET_BJUT_ATG_NX && ((JVET_BJUT_ATG_NX / 100 < 2) || (JVET_BJUT_ATG_NX / 100 > 6) || !(JVET_BJUT_ATG_NX % 100) || (JVET_BJUT_ATG_NX % 100 > 32) || (JVET_BJUT_ATG_NX / 100 < 4 && JVET_BJUT_ATG_NX % 100 > 15 && JVET_BJUT_ATG_NX % 100 != 32))
#error Unsupported NX profile
#endif
''')
 prepend('CommonLib/SequenceParameterSet.h','  bool m_tempPartPredEnabledFlag { false };','''#if JVET_BJUT_ATG_NX
  unsigned nxMode { JVET_BJUT_ATG_NX };
#endif''')
 for side in ('Encoder','Decoder'):
  enc=side=='Encoder';name='Bin'+side;sub=side+'Lib/'+name
  key='  void encodeBin(unsigned bin, unsigned ctxId);' if enc else '  unsigned decodeBin(unsigned ctxId);'
  p=lib/(sub+'.h')
  t=p.read_text();idx=t.index('class BinEncIf' if enc else 'class BinDecoderBase')
  t=t[:idx]+'#if JVET_BJUT_ATG_NX\nnamespace nx { struct Input; }\n#endif\n'+t[idx:]
  t=replace(t,key,key+'\n#if JVET_BJUT_ATG_NX\n  '+('void encodeNX(unsigned bin, 'if enc else 'unsigned decodeNX(')+'unsigned ctxId, nx::Input &v);\n#endif')
  p.write_text(t)
  p=lib/(sub+'.cpp');t=p.read_text();idx=t.index('template<class BinProbModel> '+('void TBinEncoder<BinProbModel>::encodeBin(' if enc else 'unsigned TBinDecoder<BinProbModel>::decodeBin('));end=t.index('\n}',idx)+2
  u=t[idx:end].replace('encodeBin(','encodeNX(').replace('decodeBin(','decodeNX(').replace('unsigned ctxId)','unsigned ctxId, nx::Input &v)')
  u=replace(u,'BinProbModel &probModel = m_ctx[ctxId];','''BinProbModel &probModel = m_ctx[ctxId];
  const unsigned raw=probModel.state()>>6;
  const unsigned row=nx::predict(v,ctxId,raw,probModel.getStateUsed().first,probModel.getStateUsed().second);''')
  u=u.replace('probModel.getLPS(m_range)','1 + ((m_range * std::min(row,511u-row)) >> 9)').replace('probModel.mps()','(row>>8)')
  u=replace(u,'  probModel.update(bin);','  nx::finish(v,ctxId,raw,bin);\\n  probModel.update(bin);')
  t=t[:end]+'\n#if JVET_BJUT_ATG_NX\n#include "CommonLib/NXInput.h"\n'+u+'\n#endif\n'+t[end:];p.write_text(t)
  p=lib/(side+'Lib/VLC'+('Writer' if enc else 'Reader')+'.cpp')
  s=p.read_text()
  if enc:
   key='  // Other SPS extension flags checked here.'
   s=replace(s,key,key+'''
#if JVET_BJUT_ATG_NX
  sps_extension_flags[7] = pcSPS->nxMode != 0;
#endif''')
   more='''#if JVET_BJUT_ATG_NX
        if(i==7){
          CHECK(pcSPS->nxMode>632,"Invalid NX encoder");
          xWriteCode(0x7000 + pcSPS->nxMode,16,"nx_r1_id");
          msg(INFO,"EXPERIMENT NX-R1 mask=%u SPS=0x%04x\\n",pcSPS->nxMode,0x7000+pcSPS->nxMode);
          continue;
        }
#endif'''
  else:
   key='  xReadFlag(uiCode, "sps_extension_present_flag");'
   s=replace(s,key,'''#if JVET_BJUT_ATG_NX
  pcSPS->nxMode=0;
#endif
'''+key)
   more='''        if(i==7){
#if JVET_BJUT_ATG_NX
          CHECK(bSkipTrailingExtensionBits,"Ambiguous NX extension");
          xReadCode(16,uiCode,"nx_r1_id");
          CHECK(uiCode<=0x7000 || uiCode>0x7280,"Invalid NX-R1 identity");
          pcSPS->nxMode=uiCode-0x7000;
          const auto taskId=pcSPS->nxMode/100, partId=pcSPS->nxMode%100;
          CHECK(taskId<2||taskId>6||!partId||(partId!=32&&partId>(taskId<4?15u:31u)),"Unknown NX profile");
          msg(INFO,"EXPERIMENT NX-R1 mask=%u SPS=0x%04x\\n",pcSPS->nxMode,uiCode);
          continue;
#else
          THROW("NX-R1 disabled");
#endif
        }'''
  i=s.index('        switch (SPSExtensionFlagIndex(i))',s.index(key))
  s=s[:i]+more+'\n'+s[i:];p.write_text(s)
if __name__=='__main__':patch()
