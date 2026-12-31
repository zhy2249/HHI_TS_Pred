#!/usr/bin/env python3
"""Compile observation units into a private decoder using the frozen source.
The tracked reference software is not edited. --model enables a frozen reader.
"""
import argparse,sys,json,shlex,subprocess,hashlib
from pathlib import Path
SELF=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def patch(base):
    def edit(s,needle,what):
        if s.count(needle)==2 and needle.strip().startswith("unsigned sigFlag"):return s.replace(needle,what,1)
        if s.count(needle)!=1:raise ValueError((needle,s.count(needle)))
        return s.replace(needle,what)
    def after(s,needle,add):return edit(s,needle,needle+'\n'+add)
    s=(base/'BinDecoder.cpp').read_text()
    s=after(s,'#include "BinDecoder.h"','#include "probe.hpp"')
    s=after(s,'void BinDecoderBase::start()\n{','  e8::begin(m_bitstream->getFifo());')
    s=after(s,'void BinDecoderBase::finish()\n{','  e8::end();')
    s=after(s,'void BinDecoderBase::align()\n{','  throw std::runtime_error("unsupported alignment");')
    for x,n in [('bin','1'),('value','numBins'),('bins','numBins')]:
        s=after(s,'if (tsAudit) { tsAudit->ep('+x+','+n+'); }','  e8::ep('+x+','+n+');')
    s=after(s,'  m_range -= 2;','  e8::term(m_range+2,m_value>=(m_range<<7));')
    s=edit(s,'  unsigned      bin       = probModel.mps();\n  uint32_t      lpsRange  = probModel.getLPS(m_range);','''  const unsigned row8=e8::prior(ctxId,probModel.state(),m_range);
  unsigned bin = row8>>8;
  uint32_t lpsRange = 1+((m_range * std::min(row8,511u-row8))>>9);''')
    s=after(s,'  if (tsAudit) { tsAudit->bin(ctxId,bin,probModel.estFracBits(bin)); }','  e8::done(ctxId,probModel.state(),bin,lpsRange);')
    src=(base/'CABACReader.cpp').read_text()
    # Stable original line numbers; no current outcome read by instrumentation.
    x='\n'.join(line.replace('m_binDecoder.decodeBin(',f'(e8::a.site={i},m_binDecoder).decodeBin(')
                for i,line in enumerate(src.split('\n'),1))
    x=after(x,'#include "CABACReader.h"','#include "probe.hpp"')
    x=after(x,'  partitioner.initCtu(area, ChannelType::LUMA, cs);',
        '  e8::a={}; e8::a.inter=!cs.slice->isIntra(); e8::a.qp=cs.slice->m_iSliceQp+64;')
    x=after(x,'  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };', '''  {
    auto& a=e8::a;
    a={}; a.node=++e8::node; a.phase=1; a.inter=!cs.slice->isIntra(); a.qp=cs.slice->m_iSliceQp+64;
    const auto ch=partitioner.chType;
    const auto& blk=partitioner.currArea().block(ch);
    a.channel=to_underlying(ch);a.lw=e8::bucket(blk.width);a.lh=e8::bucket(blk.height);
    a.depth=partitioner.currDepth; a.qt=partitioner.currQtDepth; a.bt=partitioner.currBtDepth;
    a.split=unsigned(partitioner.currPartLevel().split); a.part=partitioner.currPartIdx();
    for(unsigned j=0;j<6;j++)a.legal+=unsigned(canSpl[j])<<j;
    auto nearby=[&](const CodingUnit* u,uint16_t& w,uint16_t& h,uint16_t& m){
      if(!u)return;
      w=e8::bucket(u->block(ch).width);h=e8::bucket(u->block(ch).height);
      m=1+unsigned(u->skip)+2*unsigned(CU::isIntra(*u))+4*unsigned(u->rootCbf);
    };
    nearby(cuRestrictedLeft[a.channel],a.lw0,a.lh0,a.left);
    nearby(cuRestrictedAbove[a.channel],a.aw0,a.ah0,a.above);
  }''')
    x=after(x,'      colSplitPredExist = true;','      e8::a.col=1+std::clamp(6+int(currentSplitPred.qtDepth)-int(partitioner.currQtDepth),0,12);')
    x=after(x,'  const PartSplit splitMode = split_cu_mode(cs, partitioner);',
        '  e8::a.sm=unsigned(splitMode)+1; e8::a.phase=2;')
    def openfun(f,s):
        nonlocal x
        pos=x.index('\n{',x.index('void CABACReader::'+f+'('))+2
        x=x[:pos]+'\n  '+s+x[pos:]
    openfun('coding_unit','e8::a.phase=2;')
    x=after(x,'    cu_skip_flag(cu);','    e8::a.skip=1+unsigned(cu.skip);')
    x=after(x,'  pred_mode(cu);','  e8::a.mode=1+unsigned(cu.predMode);e8::a.phase=3;')
    openfun('prediction_unit','e8::a.phase=4; e8::a.mode=1+unsigned(cu.predMode);')
    openfun('cu_residual','e8::a.phase=5; e8::a.merge=1+unsigned(cu.mergeFlag);e8::a.affine=1+unsigned(cu.affine);')
    x=edit(x,'    transform_unit_last(tu, cuCtx, partitioner);',
        '    e8::resetTU();e8::a.td=trDepth;\n    transform_unit_last(tu, cuCtx, partitioner);')
    x=edit(x,'    nst_idx(tu, cuCtx);','    e8::a.phase=7;e8::a.plane=0;e8::nst(tu.cu->sbtInfo!=0,tu.noResidual,cuCtx.lfnstLastScanPos);\n    nst_idx(tu, cuCtx);')
    x=edit(x,'    mts_idx(tu, cuCtx);','    e8::a.phase=9;e8::a.plane=0;e8::resetCoeff();\n    mts_idx(tu, cuCtx);')
    x=after(x,'  bool cbfChroma = (lumaOnly ? false : (chromaCbfs.Cb || chromaCbfs.Cr));',
       '  e8::a.mask=8+cbfLuma+(!lumaOnly&&chromaCbfs.Cb?2:0)+(!lumaOnly&&chromaCbfs.Cr?4:0);')
    for fn,phase in [('residual_coding_last',6),('residual_coding_coef',8),('residual_coding_sign',10)]:
        openfun(fn,'e8::resetCoeff(); e8::a.phase='+str(phase)+'; e8::a.plane=unsigned(compID)+1;')
    x=after(x,'  tu.lastPos[compID] = cctx.scanPosLast();','''  {
    auto& a=e8::a;
    (compID==COMP_Y ? a.ypos : compID==COMP_Cb ? a.bpos : a.rpos)=unsigned(cctx.scanPosLast())+1;
  }''')
    x=after(x,'    cctx.initSubblock(subSetId);\n\n    residual_coding_subblock(cctx, coeff, stateTransTab, state);','    e8::resetCoeff();')
    x=edit(x,'    residual_coding_subblock(cctx, coeff, stateTransTab, state);',
        '    e8::a.sub=subSetId+1;e8::a.group=cctx.isLast()+1;\n    residual_coding_subblock(cctx, coeff, stateTransTab, state);')
    x=after(x,'    unsigned sigFlag = (!numNonZero && nextSigPos == inferSigPos);','''    {
      auto& a=e8::a;
      a.x=cctx.posX(nextSigPos)+1;a.y=cctx.posY(nextSigPos)+1;
      a.step=nextSigPos-minSubPos+1;a.nz=numNonZero+1;a.kind=0;a.state=state;
      a.ptr=nextSigPos+1; a.edge=sigFlag ? 1+(nextSigPos==cctx.scanPosLast()):0;
    }''')
    x=after(x,'        unsigned ctxId = cctx.greaterXCtxIdAbs(k, ctxOff);','        e8::a.kind=k;')
    x=after(x,'  const int numPredSigns    = std::min<int>(maxNumPredSigns, numSignsPredArea);',
         '  e8::a.ns=numPredSigns; e8::a.nz=numSignsPredArea;')
    for ctx in ('ctxIdxGt1','ctxIdxEq1'):
        a=x.index('    signsPredArea[k] = (e8::')
        import re
        x,n=re.subn(r'    signsPredArea\[k\] = \(e8::a.site=\d+,m_binDecoder\).decodeBin\('+ctx+r'\);',
                    lambda m:'    e8::a.step=k+1;\n'+m[0],x)
        assert n==1
    return {'BinDecoder.cpp':s,'CABACReader.cpp':x}

def build(root,build_dir,out,model):
    base=root/'source/Lib/DecoderLib'
    db=json.loads((build_dir/'compile_commands.json').read_text())
    base=Path(next(v["file"] for v in db if v["file"].endswith("/DecoderLib/CABACReader.cpp"))).parent
    if any(str(s["command"]).find("-DJVET_BJUT_ATG_E81=") >= 0 and "-DJVET_BJUT_ATG_E81=0 " not in s["command"] for s in db if "/DecoderLib.dir/" in s["command"]):raise ValueError("observer requires an OFF build")
    out.mkdir(exist_ok=True,parents=True)
    objects=[]
    for name,body in patch(SELF/"observer").items():
        src=(out/name);src.write_text(body)
        cmd=shlex.split(next(r['command'] for r in db if r['file']==str(base/name)
                             and '/DecoderLib.dir/' in r['command']))
        obj=src.with_suffix('.o')
        opt=['-I'+str(SELF),'-I'+str(base)]
        if model:opt+=['-DE8_MODEL=1']
        subprocess.run(cmd[:cmd.index('-o')]+opt+['-c',str(src),'-o',str(obj)],check=True)
        objects.append(str(obj))
    app=build_dir/'source/App/DecoderApp'
    args=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    args[args.index('-o')+1]=str(out/'pathReader')
    args[1:1]=objects
    subprocess.run(args,cwd=app,check=True)
    print("reader",sha(out/'pathReader'))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path);p.add_argument('build',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--model',action='store_true')
    a=p.parse_args()
    build(a.root.resolve(),a.build.resolve(),a.out.resolve(),a.model)

