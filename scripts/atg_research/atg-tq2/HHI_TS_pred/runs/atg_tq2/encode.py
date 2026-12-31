from native import *
def bw(s):
    s=after(s,'void BinEncoderBase::start()\n{','  tq2::profile=257;tq2::reset();')
    a='  uint32_t      lpsRange  = probModel.getLPS(m_range);'
    assert s.count(a)==1
    s=s.replace(a,'''  const unsigned origT=probModel.state_est();
  const unsigned rt=tq2::ask(ctxId,origT,probModel.getWinSizes(),probModel.getAdaptRateWeight());
  uint32_t lpsRange=1+((m_range*std::min(rt,511u-rt))>>9);''')
    s=s.replace('if (bin != probModel.mps())','if (bin != (rt>>8))')
    s=before(s,'  probModel.update(bin);','  tq2::commit(ctxId,origT,bin);')
    return '#include "wire.h"\n'+s
def vh(s):
    s=after(s,'  sps_extension_flags[SPS_EXT__REXT] = pcSPS->m_spsRangeExtension.settingsDifferFromDefaults();','  sps_extension_flags[7]=true;\n  fprintf(stderr,"TQ2-U32 encoder SPS D381\\n");')
    return before(s,'        switch (SPSExtensionFlagIndex(i))','        if(i==7){xWriteCode(0xd381,16,"tq2_id");continue;}')
def cw(s):
    s=after(s,'  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };','''  if(isEncoding()){
   tq2::obs::State q{};
   unsigned ch=to_underlying(partitioner.chType);
   tq2::obs::enterNode(q,cs,partitioner,canSpl,cuRestrictedLeft[ch],cuRestrictedAbove[ch]);
   tq2::obs::sample(tq2::node,q);tq2::past.enter();tq2::a={};tq2::a.inter=q.a.inter;
  }''')
    s=before(s,'    transform_unit_last(tu, cuCtx, partitioner);','    if(isEncoding())tq2::shelf.fresh();')
    for fn,stage in [('last',6),('coef',8)]:
        key=next(x for x in s.splitlines() if x.startswith('void CABACWriter::residual_coding_'+fn+'('))+'\n{'
        s=after(s,key,'  if(isEncoding()){tq2::a.plane=unsigned(compID)+1;tq2::shelf.expose(tu,compID,'+str(stage)+');tq2::extra=tq2::shelf.a;}')
    s=after(s,'  last_sig_coeff(cctx, tu, compID);','  if(isEncoding())tq2::shelf.last[unsigned(compID)]=cctx.scanPosLast()+1;')
    s=before(s,'    residual_coding_subblock(cctx, coeff, stateTransTab, state);','    if(isEncoding()){tq2::a.groupIndex=subSetId+1;tq2::a.span=tq2::shelf.last[unsigned(compID)];}')
    s=before(s,'  for (ctxLast = 0; ctxLast < groupIdxX; ctxLast++)','''  auto &ta=tq2::a;
  if(isEncoding()){ta.axis=1;ta.hx=ta.hy=0;ta.maxX=maxLastPosX;ta.maxY=maxLastPosY;ta.reverse=tu.cu->slice->m_reverseLastSigCoeffFlag;}''')
    for axis in ['X','Y']:
        for val in [0,1]:
            s=before(s,f'    m_binEncoder.encodeBin({val}, cctx.last{axis}CtxId(ctxLast));','    if(isEncoding())ta.h'+axis.lower()+'=ctxLast;')
    s=before(s,'  for (ctxLast = 0; ctxLast < groupIdxY; ctxLast++)','  if(isEncoding()){ta.axis=2;ta.hx=groupIdxX;}')
    s=before(s,'  if (groupIdxX > 3)','  if(isEncoding()){ta.axis=3;ta.hy=groupIdxY;}')
    s=before(s,'  if (groupIdxY > 3)','  if(isEncoding())ta.axis=4;')
    s=after(s,'  for (; nextSigPos >= minSubPos && remRegBins >= MAX_REG_BINS; nextSigPos--)\n  {','''    if(isEncoding()){
      auto &a=tq2::a;a.x=cctx.posX(nextSigPos)+1;a.y=cctx.posY(nextSigPos)+1;
      a.position=nextSigPos+1;a.step=nextSigPos-minSubPos+1;a.state=state;a.nz=numNonZero+1;
      a.kind=0;a.edge=(!numNonZero&&nextSigPos==inferSigPos)?1+(nextSigPos==cctx.scanPosLast()):0;
      tq2::shelf.inspect(cctx,coeff,nextSigPos,remRegBins);tq2::extra=tq2::shelf.a;
    }''')
    s=before(s,'        gtX            = !!(--remAbsLevel);','        if(isEncoding())tq2::a.kind=k;')
    return '#include "wire.h"\n#include "observer.h"\nnamespace tq2{inline thread_local refinement::Spectrum shelf{};}\n'+s
def build_encoder():
    cwd=bd/'source/App/EncoderApp'
    cmd=shlex.split((cwd/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
    objs=[]
    for name,transform in dict(CABACWriter=cw,VLCWriter=vh,BinEncoder=bw,EncApp=None,EncAppCfg=None,encmain=None).items():
        d,=[x for x in json.loads((bd/'compile_commands.json').read_text()) if x['file'].endswith('/'+name+'.cpp') and ('/EncoderLib.dir/' if transform else '/EncoderApp.dir/') in x['command']]
        src=P(d['file']);dest=root/('TQ2Write'+name+'.cpp') if transform else src
        if transform:dest.write_text(transform(src.read_text()))
        obj=root/('TQ2Write'+name+'.o')
        steps=shlex.split(d['command'])
        run=[a for a in steps[:steps.index('-o')] if 'lto' not in a]+['-I'+str(src.parent),'-I'+str(root),'-c',str(dest),'-o',str(obj)]
        subprocess.run(run,check=True,cwd=bd);objs.append(str(obj))
    cmd=[v for v in cmd if not v.endswith('.o')]
    cmd[cmd.index('-o')+1]=str(root/'TQ2Write');cmd[cmd.index('-o'):cmd.index('-o')]=objs;cmd[cmd.index('-flto')]='-flto=6'
    subprocess.run(cmd,cwd=cwd,check=True)
if __name__=='__main__':build_encoder()
