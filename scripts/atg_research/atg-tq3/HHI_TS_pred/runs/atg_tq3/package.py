from ref import *
old=E
import shutil
W=R.parents[1];P0=R/'R1/HHI'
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

// Independent TQ3-R1 synthesis prototype. No change to the entropy coder.
#ifndef JVET_BJUT_TQ3_R1
#define JVET_BJUT_TQ3_R1 1
#endif
#if JVET_BJUT_TQ3_R1 != 0 && JVET_BJUT_TQ3_R1 != 1
#error "JVET_BJUT_TQ3_R1 must be 0 or 1"
#endif''')
    edit('source/Lib/CommonLib/SequenceParameterSet.h','struct SPS\n{','struct SPS\n{\n#if JVET_BJUT_TQ3_R1\n  bool m_tq3R1 { false };\n#endif')
    edit('source/Lib/EncoderLib/EncLib.cpp','  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;','''  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;
#if JVET_BJUT_TQ3_R1
  sps.m_tq3R1 = sps.m_depQuantEnabledFlag;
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
#if JVET_BJUT_TQ3_R1
  sps_extension_flags[7]=pcSPS->m_tq3R1;
#endif'''),(b,'''#if JVET_BJUT_TQ3_R1
        if(i==7){
          xWriteCode(0xD3A1,16,"tq3_r1");
          fprintf(stderr,"TQ3-R1 encoder SPS D3A1\\n");
          continue;
        }
#endif
'''+b)])
    f='  xReadFlag(uiCode, "sps_extension_present_flag");'
    change('source/Lib/DecoderLib/VLCReader.cpp',[(f,'''#if JVET_BJUT_TQ3_R1
  pcSPS->m_tq3R1=false;
#endif
'''+f),(b,'''        if(i==7){
#if JVET_BJUT_TQ3_R1
          CHECK(bSkipTrailingExtensionBits, "ambiguous TQ3-R1 profile");
          xReadCode(16,uiCode,"tq3_r1");
          CHECK(uiCode!=0xD3A1,"unknown TQ3-R1 profile");
          pcSPS->m_tq3R1=true;
          fprintf(stderr,"TQ3-R1 decoder SPS D3A1\\n");
          continue;
#else
          THROW("unavailable experimental profile");
#endif
        }
'''+b)])
    i='#include "TrQuant.h"'
    f='    xIT(tu, compID, tempCoeff, pResi);'
    change('source/Lib/CommonLib/TrQuant.cpp',[(i,i+'\n#if JVET_BJUT_TQ3_R1\n#include "CellRecovery.h"\n#endif'),(f,f+'''
#if JVET_BJUT_TQ3_R1
    if(tu.cs->sps->m_tq3R1 && tq3r::applies(tu,compID,cQP)){
      auto analysis=[&](const CPelBuf &p,CoeffBuf &t){xT(tu,compID,p,t,t.width,t.height);};
      if(tq3r::recover(tu,cQP,tempCoeff,pResi,analysis))
        xIT(tu,compID,tempCoeff,pResi);
    }
#endif''')])
    dst=P0/'source/Lib/CommonLib/CellRecovery.h'
    if not dst.exists()or sha(dst)!=sha(R/'CellRecovery.h'):shutil.copy2(R/'CellRecovery.h',dst)
if __name__=='__main__':main()
