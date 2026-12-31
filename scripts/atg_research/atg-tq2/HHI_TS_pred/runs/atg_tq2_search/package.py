from data import *
import shutil
W=R.parents[1];P0=R/'Z1/HHI'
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

// Independent TQ2-Z1 synthesis prototype. No change to the entropy coder.
#ifndef JVET_BJUT_TQ2_Z1
#define JVET_BJUT_TQ2_Z1 1
#endif
#if JVET_BJUT_TQ2_Z1 != 0 && JVET_BJUT_TQ2_Z1 != 1
#error "JVET_BJUT_TQ2_Z1 must be 0 or 1"
#endif''')
    edit('source/Lib/CommonLib/SequenceParameterSet.h','struct SPS\n{','struct SPS\n{\n#if JVET_BJUT_TQ2_Z1\n  bool m_tq2Z1 { false };\n#endif')
    edit('source/Lib/EncoderLib/EncLib.cpp','  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;','''  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;
#if JVET_BJUT_TQ2_Z1
  sps.m_tq2Z1 = sps.m_depQuantEnabledFlag;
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
#if JVET_BJUT_TQ2_Z1
  sps_extension_flags[7]=pcSPS->m_tq2Z1;
#endif'''),(b,'''#if JVET_BJUT_TQ2_Z1
        if(i==7){
          xWriteCode(0xD2B1,16,"tq2_z1");
          fprintf(stderr,"TQ2-Z1 encoder SPS D2B1\\n");
          continue;
        }
#endif
'''+b)])
    f='  xReadFlag(uiCode, "sps_extension_present_flag");'
    change('source/Lib/DecoderLib/VLCReader.cpp',[(f,'''#if JVET_BJUT_TQ2_Z1
  pcSPS->m_tq2Z1=false;
#endif
'''+f),(b,'''        if(i==7){
#if JVET_BJUT_TQ2_Z1
          CHECK(bSkipTrailingExtensionBits, "ambiguous TQ2-Z1 profile");
          xReadCode(16,uiCode,"tq2_z1");
          CHECK(uiCode!=0xD2B1,"unknown TQ2-Z1 profile");
          pcSPS->m_tq2Z1=true;
          fprintf(stderr,"TQ2-Z1 decoder SPS D2B1\\n");
          continue;
#else
          THROW("unavailable experimental profile");
#endif
        }
'''+b)])
    i='#include "TrQuant.h"'
    f='  DTRACE_COEFF_BUF(D_TCOEFF, tempCoeff, tu, tu.cu->predMode, compID);'
    change('source/Lib/CommonLib/TrQuant.cpp',[(i,i+'\n#if JVET_BJUT_TQ2_Z1\n#include "SparseLift.h"\n#endif'),(f,'''#if JVET_BJUT_TQ2_Z1
  tq2z::reconstruct(tu,compID,tempCoeff,cQP);
#endif
'''+f)])
    dst=P0/'source/Lib/CommonLib/SparseLift.h'
    if not dst.exists()or sha(dst)!=sha(R/'SparseLift.h'):shutil.copy2(R/'SparseLift.h',dst)
    shutil.copy2(R/'basis_table.h',dst.parent/'basis_table.h')
if __name__=='__main__':main()
