from ref import *
old=E
import shutil
W=R.parents[1];P0=R/'R2/HHI'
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

// Independent TQ3-R2 synthesis prototype. No change to the entropy coder.
#ifndef JVET_BJUT_TQ3_R2
#define JVET_BJUT_TQ3_R2 1
#endif
#if JVET_BJUT_TQ3_R2 != 0 && JVET_BJUT_TQ3_R2 != 1
#error "JVET_BJUT_TQ3_R2 must be 0 or 1"
#endif''')
    edit('source/Lib/CommonLib/SequenceParameterSet.h','struct SPS\n{','struct SPS\n{\n#if JVET_BJUT_TQ3_R2\n  bool m_tq3R2 { false };\n#endif')
    edit('source/Lib/EncoderLib/EncLib.cpp','  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;','''  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;
#if JVET_BJUT_TQ3_R2
  sps.m_tq3R2 = sps.m_depQuantEnabledFlag;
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
#if JVET_BJUT_TQ3_R2
  sps_extension_flags[7]=pcSPS->m_tq3R2;
#endif'''),(b,'''#if JVET_BJUT_TQ3_R2
        if(i==7){
          xWriteCode(0xD3A2,16,"tq3_r2");
          fprintf(stderr,"TQ3-R2 encoder SPS D3A2\\n");
          continue;
        }
#endif
'''+b)])
    f='  xReadFlag(uiCode, "sps_extension_present_flag");'
    change('source/Lib/DecoderLib/VLCReader.cpp',[(f,'''#if JVET_BJUT_TQ3_R2
  pcSPS->m_tq3R2=false;
#endif
'''+f),(b,'''        if(i==7){
#if JVET_BJUT_TQ3_R2
          CHECK(bSkipTrailingExtensionBits, "ambiguous TQ3-R2 profile");
          xReadCode(16,uiCode,"tq3_r2");
          CHECK(uiCode!=0xD3A2,"unknown TQ3-R2 profile");
          pcSPS->m_tq3R2=true;
          fprintf(stderr,"TQ3-R2 decoder SPS D3A2\\n");
          continue;
#else
          THROW("unavailable experimental profile");
#endif
        }
'''+b)])
    i='#include "TrQuant.h"'
    # Only the two reconstruction callers provide a live prediction buffer.
    a='  void preCalcTrans(TransformUnit &tu, const CompID &compID, const CPelBuf &res, const TransList &tl, TransBuffer &tbuf,'
    change('source/Lib/CommonLib/TrQuant.h',[(a,'''#if JVET_BJUT_TQ3_R2
  void invInterCells(TransformUnit &tu, CompID compID, PelBuf &residual, const QpParam &qp,
                     bool skipDequant, const CPelBuf &pred);
#endif
'''+a)])
    f='std::pair<int64_t, int64_t> TrQuant::fwdTransformICT(const TransformUnit &tu, const CompID **'
    f=f[:f.index('(')]+'('
    change('source/Lib/CommonLib/TrQuant.cpp',[(i,i+'\n#if JVET_BJUT_TQ3_R2\n#include "CellRecovery.h"\n#endif'),(f,'''#if JVET_BJUT_TQ3_R2
// The ALF residual feature has no live prediction. Keep invTransformNxN unchanged for that caller.
void TrQuant::invInterCells(TransformUnit &tu, CompID compID, PelBuf &residual, const QpParam &qp,
                            bool skipDequant, const CPelBuf &pred)
{
  invTransformNxN(tu,compID,residual,qp,skipDequant);
  if(!tu.cs->sps->m_tq3R2 || !tq3r::applies(tu,compID,qp))return;
  auto analysis=[&](const CPelBuf &p,CoeffBuf &t){xT(tu,compID,p,t,t.width,t.height);};
  CoeffBuf tmp(m_tempCoeff,tu.blocks[compID]);
  if(tq3r::recover(tu,qp,tmp,residual,analysis,pred))
    xIT(tu,compID,tmp,residual);
}
#endif

'''+f)])
    for src,call,args in [
       ('EncoderLib/InterSearch','                m_pcTrQuant->invTransformNxN(tu, compID, resiBuf, cQP, hasSignPred);','tu, compID, resiBuf, cQP, hasSignPred, tu.cs->getPredBuf(compArea)'),
       ('DecoderLib/DecCu','    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);','currTU, compID, resiBuf, cQP, hasSignPred, cs.getPredBuf(area)')]:
        indent=call[:call.index('m_pc')]
        new='#if JVET_BJUT_TQ3_R2\n'+indent+'if(compID == COMP_Y)\n'+indent+'  m_pcTrQuant->invInterCells('+args+');\n'+indent+'else\n#endif\n  '+call
        change('source/Lib/'+src+'.cpp',[(call,new)])
    dst=P0/'source/Lib/CommonLib/CellRecovery.h'
    t=(R/'CellRecovery.h').read_text().replace('TQ3-R1','TQ3-R2').replace('Analysis transform, int rule=1','Analysis transform, const CPelBuf &pred').replace('  const CPelBuf pred=tu.cs->getPredBuf(b);\n','').replace('level>1 || (rule==2&&level!=0) || (rule==3&&level!=1)','level>1').replace('rule==4?32:16','32')
    if not dst.exists()or dst.read_text()!=t:dst.write_text(t)
if __name__=='__main__':main()
