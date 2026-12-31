from ref import *
old=E
import shutil
W=R.parents[1];P0=R/'P1/HHI'
def edit(path,key,value):
    s=(W/path).read_text()
    assert s.count(key)==1
    f=P0/path
    s=s.replace(key,value)
    if f.read_text()!=s:f.write_text(s)
def main():
    if not (P0/'source').exists():
        P0.mkdir(exist_ok=True,parents=True)
        for q in ['cfg','source','thirdparty','cmake','models','tests']:shutil.copytree(W/q,P0/q)
        for q in ['CMakeLists.txt','CMakePresets.json','README.md','COPYING']:shutil.copyfile(W/q,P0/q)
        shutil.copyfile(old.parents[1]/'Makefile',P0/'Makefile')
        (P0/'scripts').mkdir(exist_ok=True)
        for q in (W/'scripts').glob('ts_*test.cpp'):shutil.copyfile(q,P0/'scripts'/q.name)
    edit('source/Lib/CommonLib/TypeDef.h','#define CABAC_RETRAINED_INIT 1','''#define CABAC_RETRAINED_INIT 1

// Independent TQ4-P1 DQ reconstruction lattice and matched trellis. One flag per intra CTU.
#ifndef JVET_BJUT_TQ4_P1
#define JVET_BJUT_TQ4_P1 1
#endif
#if JVET_BJUT_TQ4_P1 != 0 && JVET_BJUT_TQ4_P1 != 1
#error "JVET_BJUT_TQ4_P1 must be 0 or 1"
#endif''')
    edit('source/Lib/CommonLib/SequenceParameterSet.h','struct SPS\n{','struct SPS\n{\n#if JVET_BJUT_TQ4_P1\n  bool m_tq4P1 { false };\n#endif')
    edit('source/Lib/EncoderLib/EncLib.cpp','  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;','''  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;
#if JVET_BJUT_TQ4_P1
  sps.m_tq4P1 = sps.m_depQuantEnabledFlag;
#endif''')
    def change(file,pairs):
        t=(W/file).read_text()
        for u,v in pairs:
            assert t.count(u)==1,u
            t=t.replace(u,v)
        if (P0/file).read_text()!=t:(P0/file).write_text(t)
    a='  // Other SPS extension flags checked here.'
    b='        switch (SPSExtensionFlagIndex(i))'
    change('source/Lib/EncoderLib/VLCWriter.cpp',[(a,a+'''
#if JVET_BJUT_TQ4_P1
  sps_extension_flags[7]=pcSPS->m_tq4P1;
#endif'''),(b,'''#if JVET_BJUT_TQ4_P1
        if(i==7){
          xWriteCode(0xD4A1,16,"tq4_p1");
          fprintf(stderr,"TQ4-P1 encoder SPS D4A1\\n");
          continue;
        }
#endif
'''+b)])
    f='  xReadFlag(uiCode, "sps_extension_present_flag");'
    change('source/Lib/DecoderLib/VLCReader.cpp',[(f,'''#if JVET_BJUT_TQ4_P1
  pcSPS->m_tq4P1=false;
#endif
'''+f),(b,'''        if(i==7){
#if JVET_BJUT_TQ4_P1
          CHECK(bSkipTrailingExtensionBits, "ambiguous TQ4-P1 profile");
          xReadCode(16,uiCode,"tq4_p1");
          CHECK(uiCode!=0xD4A1,"unknown TQ4-P1 profile");
          pcSPS->m_tq4P1=true;
          fprintf(stderr,"TQ4-P1 decoder SPS D4A1\\n");
          continue;
#else
          THROW("unavailable experimental profile");
#endif
        }
'''+b)])
    macro='#if JVET_BJUT_TQ4_P1\n'
    def after(file,a,b):edit('source/Lib/'+file,a,a+'\n'+macro+b+'\n#endif')
    after('CommonLib/Picture.h','  int               m_ctuNums;', '  std::vector<uint8_t> m_tq4Flags;')
    after('CommonLib/Picture.cpp','  m_cs->pcv                 = pps.pcv;', '  m_tq4Flags.assign(m_cs->pcv->sizeInCtus, 2);')
    after('EncoderLib/EncCu.cpp','  R13SearchDiagnostic::CtuScope r13CtuTrace(cs,area,ctuRsAddr,m_CABACEstimator->getCtx());','  if(cs.sps->m_tq4P1) cs.picture->m_tq4Flags[ctuRsAddr]=2;')
    for n in ('EncoderLib/CABACWriter','DecoderLib/CABACReader'):
        f='source/Lib/'+n+'.cpp'
        a='  CUCtx           cuCtx(qps[ChannelType::LUMA]);'
        op='m_binEncoder.encodeBinEP(cs.picture->m_tq4Flags[ctuRsAddr]==1);' if n.startswith('E')else'cs.picture->m_tq4Flags[ctuRsAddr]=uint8_t(m_binDecoder.decodeBinEP());'
        key='#include "'+n.split('/')[1]+'.h"'
        change(f,[(key,key+'\n'+macro+'#include "CommonLib/LatticeP1.h"\n#endif'),(a,macro+'  if(tq4::signalled(cs)) '+op+'\n#endif\n'+a)])
    file='source/Lib/CommonLib/DepQuant.cpp'
    t=(W/file).read_text()
    def once(k,v):
        nonlocal t
        assert t.count(k)==1,k
        t=t.replace(k,v)
    once('namespace DQIntern\n{',macro+'#include "LatticeP1.h"\n#endif\n\nnamespace DQIntern\n{')
    once('  Quantizer m_quant;', '  Quantizer m_quant;\n'+macro+'  tq4::Lattice m_lattice;\n#endif')
    i=t.index('      // TCQ with 4 states');j=t.index('      // scalar quantization',i)
    section=t[i:j];orig=section
    section=section.replace('lastOffset, pqData','lastOffset, first')
    section=section.replace('      // TCQ with 4 states','''    // TCQ with 4 states
#if JVET_BJUT_TQ4_P1
    PQData entry[4];
    const PQData *first=pqData;
    if(m_lattice.use){
      for(int r=0;r<4;r++){
        if(near0 && r!=1 && r!=2) continue;
        const int k=2*pqData[r].absLevel-(r&1);
        entry[r]=pqData[r];
        entry[r].deltaDist=m_lattice.delta(absCoeff,k,true);
        pqData[r].deltaDist=m_lattice.delta(absCoeff,k,false);
      }
      first=entry;
    }
#else
    const PQData *first=pqData;
#endif''')
    once(orig,section)
    once('  m_quant.initQuantBlock(tu, compID, cQP, lambda);','''  m_quant.initQuantBlock(tu, compID, cQP, lambda);
#if JVET_BJUT_TQ4_P1
  m_lattice.begin(tu,compID,cQP,lambda);
#endif''')
    k='    //----- dequant coefficients -----'
    once(k,'''#if JVET_BJUT_TQ4_P1
  tq4::Lattice grid;
  const bool applyGrid=tq4::applies(tu,compID,cQP) && tq4::flag(tu)==1;
  if(applyGrid) grid.init(tu,cQP);
#endif
'''+k)
    k='      tCoeff[rasterPos] = (TCoeff)Clip3<int64_t>(minTCoeff, maxTCoeff, qSgn * nomTCoeff);'
    once(k,'''#if JVET_BJUT_TQ4_P1
      if(applyGrid)nomTCoeff=grid.project(int(std::min<int64_t>(32767,nomTCoeff)),int(qAbs),scanIdx==lastScanIdx);
#endif
'''+k)
    dst=P0/file
    if dst.read_text()!=t:dst.write_text(t)
    dst=P0/'source/Lib/CommonLib/LatticeP1.h'
    if not dst.exists() or sha(dst)!=sha(R/'LatticeP1.h'):shutil.copyfile(R/'LatticeP1.h',dst)
if __name__=='__main__':main()
