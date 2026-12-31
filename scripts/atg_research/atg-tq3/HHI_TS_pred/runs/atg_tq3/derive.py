from pathlib import Path as P
s=P('package.py').read_text().replace("R1/HHI","R2/HHI").replace("tq3R1","tq3R2").replace('TQ3_R1','TQ3_R2').replace('TQ3-R1','TQ3-R2').replace('tq3_r1','tq3_r2').replace('D3A1','D3A2')
s=s[:s.index("    f='    xIT")] + r"""    # Only the two reconstruction callers provide a live prediction buffer.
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
"""
P('r2.py').write_text(s)
