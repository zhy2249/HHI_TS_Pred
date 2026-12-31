from data import *
import shlex
W=R.parents[1];p1=W/'runs/atg_tq2_dq/D1/HHI';b=p1/'build/vscode-r'
S=p1/'source/Lib';db=jsonfile=lambda p:json.loads(p.read_text())
def after(s,a,t):
 assert s.count(a)==1,a
 return s.replace(a,a+'\n'+t)
def patch(s,name):
 if name=='DecCu':
    s=after(s,'    m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);','    if(isLuma(compID))fold::test(*m_pcTrQuant,tu,piPred,piResi,cQP,m_pcReshape->m_fwdLUT,slice.m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||slice.isIntra()),false,1);')
    s=after(s,'    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);','    if(isLuma(compID))fold::test(*m_pcTrQuant,currTU,cs.getPredBuf(currTU.blocks[compID]),resiBuf,cQP,m_pcReshape->m_fwdLUT,cs.slice->m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||cs.slice->isIntra()),lumaReshape,0);')
    return '#include "sample.h"\n'+s
 if name=='CABACReader':
    s=after(s,'void CABACReader::residual_coding_last(TransformUnit &tu, CompID compID, CUCtx &cuCtx)\n{','  fold::capture(tu,compID,getCtx());')
    return '#include "collect.h"\n'+s
 if name=='TrQuant':
    assert '#include "DQBalance.h"' in s
    return '#include "collect.h"\n'+s.replace('#include "DQBalance.h"','#include "candidate.h"')
 assert name=='DepQuant'
 i=s.index('  else if constexpr (qm > 0)\n  {\n      // TCQ with 4 states')
 j=s.index('      // scalar quantization',i)
 part=s[i:j].replace('      // TCQ with 4 states','    // Physical prices change. Transition and syntax still use the ordinary DQ state.\n    auto first=pqData[2];\n    if(first.absLevel==1)first.deltaDist+=fold::bias(2,absCoeff);\n    if(pqData[2].absLevel==1)pqData[2].deltaDist+=fold::bias(0,absCoeff);\n    if(pqData[1].absLevel==1)pqData[1].deltaDist+=fold::bias(1,absCoeff);').replace('m_startState.checkRdCostStart(lastOffset, pqData[2], decisions[1]);','m_startState.checkRdCostStart(lastOffset, first, decisions[1]);')
 assert part.count('lastOffset, first,')==2
 s=s[:i]+part+s[j:]
 s=s.replace('  if (firstTestPos < 0)\n  {\n    return;', '  firstTestPos=numCoeff-1;\n  if (firstTestPos < 0)\n  {\n    return;')
 assert 'firstTestPos=numCoeff-1' in s
 s=after(s,'  //===== find best path =====','''  for(int t=0;t<4;t++){
    auto &dst=fold::leaf[t];dst.last=-1;dst.val=m_trellis[t].rdCost;std::fill_n(dst.q,numCoeff,0);
    if(dst.val>=(int64_t(1)<<50))continue;
    int id=t;
    for(int j=0;id>=0&&j<numCoeff;j++){
      if(id>=8)abort();
      auto dec=m_trellis[j*8+id];int pos=tuPars.m_scanId2BlkPos[j].idx;
      if(dec.absLevel<0){dst.last=-1;break;}
      dst.q[pos]=tCoeff[pos]<0?-dec.absLevel:dec.absLevel;
      id=dec.prevId;if(dec.absLevel)dst.last=j;
    }
    if(id!=-1)dst.last=-1;
  }''')
 return '#include "collect.h"\n'+s+'''
namespace fold{
void solve(TransformUnit&tu,const CCoeffBuf&src,const QpParam&qp,double lam,const Ctx&ctx){
 static bool ready=false;if(!ready){DQIntern::g_Rom.init();ready=true;}
 static DQIntern::DepQuant quant;
 TCoeff sum=0;
 quant.quant(tu,src,COMP_Y,qp,lam,ctx,sum,false,nullptr);
}
}
'''
if __name__!="__main__":pass
if __name__=='__main__':
    obj=[]
    for nm,lib in [('TrQuant','CommonLib'),('DepQuant','CommonLib'),('CABACReader','DecoderLib'),('DecCu','DecoderLib')]:
     d,=[x for x in db(b/'compile_commands.json')if x['file'].endswith('/'+nm+'.cpp')and '/'+lib+'.dir/'in x['command']]
     file=S/lib/(nm+'.cpp');out=R/(nm+'.cpp');out.write_text(patch(file.read_text(),nm))
     cmd=shlex.split(d['command']);cmd=cmd[:cmd.index('-o')]+['-I'+str(S/lib),'-I'+str(S/'EncoderLib'),'-I'+str(R),'-o',str(out.with_suffix('.o')),'-c',str(out)]
     subprocess.run(cmd,cwd=b,check=True)
     obj.append(str(out.with_suffix('.o')))
    cwd=b/'source/App/DecoderApp';cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(R/'Shadow');cmd[cmd.index('-o'):cmd.index('-o')]=obj
    cmd+=['-Wl,--start-group']+[str(b.parents[1]/'lib/release'/('lib'+x+'.a')) for x in ['EncoderLib','DecoderLib','Utilities','CommonLib']]+['-Wl,--end-group']
    subprocess.run(cmd,cwd=cwd,check=True)
