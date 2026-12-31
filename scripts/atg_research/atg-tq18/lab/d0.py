from dq import *
def update(k,a,b):
 p=S/k;x=p.read_text();assert x.count(a)==1,(k,a,x.count(a));p.write_text(x.replace(a,b))
def d0():
 n='Lib/CommonLib/DepQuant.cpp';h='Lib/CommonLib/DepQuant.h'
 update(h,'  const tq18::Paths* tq18Alternatives() const;','''  const tq18::Paths* tq18Alternatives() const;
#if JVET_BJUT_TQ18 == 2
  int tq18Request() const;
  void tq18Alternate(TransformUnit&, const CCoeffBuf&, TCoeff&, const QpParam&, const Ctx&);
#endif''')
 update(n,'  bool extraBasis = false;', '''  bool extraBasis = false;
#if JVET_BJUT_TQ18 == 2
  tq16::Atom request = tq16::Atom::unchanged;
#endif''')
 update(n,'  if (engine.tqBank && !engine.extraBasis) engine.tqBank->pool.clear();','''  if (engine.tqBank && !engine.extraBasis) engine.tqBank->pool.clear();
#if JVET_BJUT_TQ18 == 2
  if (!engine.extraBasis) engine.request=tq16::Atom::unchanged;
#endif''')
 update(n,'    if (orig.active(intra))\n    {','''    if (orig.active(intra))
    {
#if JVET_BJUT_TQ18 == 2
      if (!extraBasis)
        request=tq16::select(intra,slot,slot==5 ? 2 : 1);
#endif''')
 update(n,'const tq18::Paths* DepQuant::tq18Alternatives() const','''#if JVET_BJUT_TQ18 == 2
int DepQuant::tq18Request() const
{
  return int(static_cast<const DQIntern::DepQuant*>(p)->request);
}

void DepQuant::tq18Alternate(TransformUnit& tu, const CCoeffBuf& coeff, TCoeff& sum,
                            const QpParam& qp, const Ctx& ctx)
{
  auto& eng=*static_cast<DQIntern::DepQuant*>(p);
  auto& pool=eng.tqBank->pool;
  // Preserve the best legal ordinary geometry. Compare one candidate from
  // each geometry by actual fractional rate and reconstruction in the owner.
  const int n=int(tu.Y().area());
  tq18::Word keep;
  const bool had=pool.count>0;
  if(had)
  {
    keep.last=pool.words[0].last; keep.sum=pool.words[0].sum; keep.score=pool.words[0].score;
    std::memcpy(keep.q,pool.words[0].q,n*sizeof(TCoeff));
  }
  pool.clear();
  eng.extraBasis=true;
  quant(tu,COMP_Y,coeff,sum,qp,ctx);
  eng.extraBasis=false;
  if(had)
  {
    if(pool.count>1)pool.count=1;
    pool.add(keep,n);
  }
  if (pool.count)pool.words[0].install(tu,sum);
  else
  {
    tu.getCoeffs(COMP_Y).fill(0);
    tu.lastPos[COMP_Y]=-1;
    sum=0;
  }
}
#endif

const tq18::Paths* DepQuant::tq18Alternatives() const''')
 k='Lib/CommonLib/TrQuant.cpp'
 update(k,'void TrQuant::invTransformNxN(',(lab/'basis.inc').read_text()+'\nvoid TrQuant::invTransformNxN(')
 update(k,'    xIT(tu, compID, tempCoeff, pResi);','''#if JVET_BJUT_TQ18 == 2
    if (compID==COMP_Y && isMTS(tu.mtsIdx[COMP_Y]) && tq18::eligible(tu))
    {
      const bool intra=CU::isIntra(*tu.cu);
      const auto a=tq18::summarize(tu);
      const int slot=tu.mtsIdx[COMP_Y]-MtsType::MTS_1;
      if (tq18::replacement(a,intra,slot))
      {
        tq18::inverse(tq16::select(intra,slot,a.s),tempCoeff.buf,m_tmp,pResi);
        return;
      }
    }
#endif
    xIT(tu, compID, tempCoeff, pResi);''')
 update('Lib/CommonLib/TrQuant.h','                TransBuffer &tcoeff);','''                TransBuffer &tcoeff
#if JVET_BJUT_TQ18 == 2
                , const Pel* analysisResidual = nullptr
#endif
                );''')
 update(k,'                       TransBuffer &tcoeff)\n{','''                       TransBuffer &tcoeff
#if JVET_BJUT_TQ18 == 2
                       , const Pel* analysisResidual
#endif
                       )
{''')
 update(k,'  xQuant(tu, compID, orgCoeff, absSum, cQP, ctx);','''  xQuant(tu, compID, orgCoeff, absSum, cQP, ctx);
#if JVET_BJUT_TQ18 == 2
  if (compID==COMP_Y && isMTS(ttype) && m_quant->tq18Request())
  {
    const auto atom=tq16::Atom(m_quant->tq18Request());
    tq18::forward(atom,analysisResidual,m_tmp,m_blk,int(area.width),int(area.height));
    m_quant->tq18Alternate(tu,CCoeffBuf(m_blk,area),absSum,cQP,ctx);
  }
#endif''')
 for cls,q,x in [('Intra','m_pcTrQuant->quantNxN(tu, COMP_Y, qp, absSum, m_CABACEstimator->getCtx(), ptList.trCoeffs);','ptList.res'),('Inter','m_pcTrQuant->quantNxN(tu, compID, cQP, currAbsSum, m_CABACEstimator->getCtx(), tl.trCoeffs);','tl.res[COMP_Y]')]:
  update('Lib/EncoderLib/'+cls+'Search.cpp',q,q[:-2]+'\n#if JVET_BJUT_TQ18 == 2\n                , '+x+'\n#endif\n                );')
if __name__=='__main__':setup();core();owners();d0()
