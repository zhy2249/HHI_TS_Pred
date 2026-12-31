from pathlib import Path as P
import shlex,subprocess,json,sys
root=P.cwd(); w=root.parents[1];bd=root/'bd'
def relink(tag,targets):
    objs=[]
    for name,transform in targets.items():
        d,=[x for x in json.loads((bd/'compile_commands.json').read_text()) if x['file'].endswith('/'+name+'.cpp') and '/DecoderLib.dir/' in x['command']]
        src=P(d['file']);dest=root/(tag+name+'.cpp')
        dest.write_text(transform(src.read_text()))
        obj=dest.with_suffix('.o')
        cmd=shlex.split(d['command'])
        cmd=[a for a in cmd[:cmd.index('-o')] if 'lto' not in a]+['-I'+str(src.parent),'-I'+str(root),'-c',str(dest),'-o',str(obj)]
        subprocess.run(cmd,check=True,cwd=bd);objs.append(str(obj))
    cwd=bd/'source/App/DecoderApp'
    cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(root/tag);cmd[cmd.index('-o'):cmd.index('-o')]=objs;cmd[cmd.index('-flto')]='-flto=6'
    subprocess.run(cmd,cwd=cwd,check=True)
def after(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,a+'\n'+b)
def local(s):
    s=after(s,'    residual_coding_subblock(cctx, coeff, stateTransTab, state);','    Tq::current=nullptr;')
    s=s.replace('    residual_coding_subblock(cctx, coeff, stateTransTab, state);','    if(subSetId==0)Tq::enter(tu,compID);\n    residual_coding_subblock(cctx, coeff, stateTransTab, state);')
    s=after(s,'  for (; nextSigPos >= minSubPos && remRegBins >= MAX_REG_BINS; nextSigPos--)\n  {','    if(nextSigPos==5)Tq::capture(getCtx(),state,remRegBins);')
    s=after(s,'  const uint16_t ctxIdxEq1        = ctx(CU::isIntra(*tu.cu) ? 0 : 2);','  Tq::pred(tu,compID,getCtx(),ctxIdxGt1,ctxIdxEq1);')
    return '#include "local.h"\n'+s
def decoder(s):
    s=after(s,'    m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);','    if(isLuma(compID))Tq::test(*m_pcTrQuant,tu,piPred,piResi,cQP,m_pcReshape->m_fwdLUT,slice.m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||slice.isIntra()),false,1);')
    s=after(s,'    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);','    if(isLuma(compID))Tq::test(*m_pcTrQuant,currTU,cs.getPredBuf(currTU.blocks[compID]),resiBuf,cQP,m_pcReshape->m_fwdLUT,cs.slice->m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||cs.slice->isIntra()),lumaReshape,0);')
    return '#include "local.h"\n'+s
if __name__=='__main__':relink('TQ2Local',{'CABACReader':local,'DecCu':decoder})
