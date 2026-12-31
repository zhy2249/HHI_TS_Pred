from build import *
def before(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b+'\n'+a)
def entropy(s):
    s=after(s,'void BinDecoderBase::start()\n{','  tq2::reset();')
    a='''  unsigned      bin       = probModel.mps();
  uint32_t      lpsRange  = probModel.getLPS(m_range);'''
    assert s.count(a)==1
    s=s.replace(a,'''  const unsigned origT=probModel.state_est();
  const unsigned rt=tq2::ask(ctxId,origT,probModel.getWinSizes(),probModel.getAdaptRateWeight());
  unsigned bin=rt>>8;
  uint32_t lpsRange=1+((m_range*std::min(rt,511u-rt))>>9);''')
    s=before(s,'  probModel.update(bin);','  tq2::commit(ctxId,origT,bin);')
    return '#include "wire.h"\n'+s
def header(s):
    s=before(s,'  xReadFlag(uiCode, "sps_extension_present_flag");','  tq2::profile=0;')
    s=before(s,'        switch (SPSExtensionFlagIndex(i))','''        if(i==7){
          CHECK(bSkipTrailingExtensionBits,"ambiguous TQ2 extension");
          xReadCode(16,uiCode,"tq2_id");tq2::select(uiCode);continue;
        }''')
    return '#include "wire.h"\n'+s
def reader(s):
    s=after(s,'  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };','''  if(tq2::profile){
   tq2::obs::State q{};
   unsigned ch=to_underlying(partitioner.chType);
   tq2::obs::enterNode(q,cs,partitioner,canSpl,cuRestrictedLeft[ch],cuRestrictedAbove[ch]);
   tq2::obs::sample(tq2::node,q);tq2::past.enter();tq2::a={};tq2::a.inter=q.a.inter;
  }''')
    s=before(s,'    transform_unit_last(tu, cuCtx, partitioner);','    tq2::shelf.fresh();')
    for fn,stage in [('last',6),('coef',8)]:
        key=next(x for x in s.splitlines() if x.startswith('void CABACReader::residual_coding_'+fn+'('))+'\n{'
        s=after(s,key,'  if(tq2::profile){tq2::a.plane=unsigned(compID)+1;tq2::shelf.expose(tu,compID,'+str(stage)+');tq2::extra=tq2::shelf.a;}')
    s=after(s,'  tu.lastPos[compID] = cctx.scanPosLast();','  tq2::shelf.last[unsigned(compID)]=cctx.scanPosLast()+1;')
    s=before(s,'    residual_coding_subblock(cctx, coeff, stateTransTab, state);','    tq2::a.groupIndex=subSetId+1;tq2::a.span=tq2::shelf.last[unsigned(compID)];')
    s=before(s,'  for (; posLastX < maxLastPosX; posLastX++)','''  auto &ta=tq2::a;ta.axis=1;ta.hx=ta.hy=0;ta.maxX=maxLastPosX;ta.maxY=maxLastPosY;ta.reverse=tu.cu->slice->m_reverseLastSigCoeffFlag;''')
    s=before(s,'    if (!m_binDecoder.decodeBin(cctx.lastXCtxId(posLastX)))','    ta.hx=posLastX;')
    s=before(s,'  for (; posLastY < maxLastPosY; posLastY++)','  ta.axis=2;ta.hx=posLastX;')
    s=before(s,'    if (!m_binDecoder.decodeBin(cctx.lastYCtxId(posLastY)))','    ta.hy=posLastY;')
    s=before(s,'  if (posLastX > 3)','  ta.axis=3;ta.hy=posLastY;')
    s=before(s,'  if (posLastY > 3)','  ta.axis=4;')
    s=after(s,'  for (; nextSigPos >= minSubPos && remRegBins >= MAX_REG_BINS; nextSigPos--)\n  {\n    int      blkPos  = cctx.blockPos(nextSigPos);\n    unsigned sigFlag = (!numNonZero && nextSigPos == inferSigPos);','''    if(tq2::profile){
      auto &a=tq2::a;a.x=cctx.posX(nextSigPos)+1;a.y=cctx.posY(nextSigPos)+1;
      a.position=nextSigPos+1;a.step=nextSigPos-minSubPos+1;a.state=state;a.nz=numNonZero+1;
      a.kind=0;a.edge=sigFlag?1+(nextSigPos==cctx.scanPosLast()):0;
      tq2::shelf.inspect(cctx,coeff,nextSigPos,remRegBins);tq2::extra=tq2::shelf.a;
    }''')
    s=before(s,'        gtX            = m_binDecoder.decodeBin(ctxId);','        tq2::a.kind=k;')
    return '#include "wire.h"\n#include "observer.h"\nnamespace tq2{inline thread_local refinement::Spectrum shelf{};}\n'+s
if __name__=='__main__':relink('TQ2Read',{'VLCReader':header,'CABACReader':reader,'BinDecoder':entropy})
