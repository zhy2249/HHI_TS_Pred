"""Apply estimator pricing only inside the isolated E10.4 distribution."""
from install104 import *
enc=P('source/Lib/EncoderLib')
def patch(path,edits):
    s=(W/path).read_text()
    for a,b in edits:
        assert s.count(a)==1,(path,a[:55],s.count(a))
        s=s.replace(a,b)
    put(path,s)
def inject():
    patch(common/'TypeDef.h',[('#ifndef __COMMONDEF__','''// Encoder only. 0 old RDO, 1 shadow prices, 2 full local correction,
// 3 half correction, 4 full correction including preliminary pruning.
#ifndef JVET_BJUT_ATG_E104_RDO
#define JVET_BJUT_ATG_E104_RDO 0
#endif
#if JVET_BJUT_ATG_E104_RDO < 0 || JVET_BJUT_ATG_E104_RDO > 4
#error "Invalid E10.4 encoder pricing policy"
#endif

#ifndef __COMMONDEF__''')])
    patch(dest/'Mode.h',[(':-1;\n}\n}', ''':-1;
}
inline int priceMode(){
  static const int cached=[](){
    const auto *s=std::getenv("HHI_ATG_E104_RDO");
    if(!s)return encoderMode()==1?int(JVET_BJUT_ATG_E104_RDO):0;
    if(*s<'0'||*s>'4'||s[1]||(*s!='0'&&encoderMode()!=1))return -1;
    return *s-'0';
  }();
  return cached;
}
}''')])
    patch(P('source/App/EncoderApp/encmain.cpp'),[('  if(e104profile<0){','''  fprintf(stdout,"E10.4 split pricing=%d\\n",e104::priceMode());
  if(e104profile<0||e104::priceMode()<0){''')])
    patch(enc/'CABACWriter.h',[('const PartSplit split, const CodingStructure &cs, Partitioner &pm);','''const PartSplit split, const CodingStructure &cs, Partitioner &pm
#if JVET_BJUT_ATG_E104
                     , int64_t *quote = nullptr
#endif
                     );''')])
    p=enc/'CABACWriter.cpp'
    s=(W/p).read_text()
    i=s.index('void CABACWriter::split_cu_mode')
    j=s.index('\n}',i)+2
    seg=s[i:j].replace('Partitioner &partitioner)','''Partitioner &partitioner
#if JVET_BJUT_ATG_E104
                              , int64_t *quote
#endif
                              )''')
    assert seg.count('m_binEncoder.encodeBin(')==5
    seg=seg.replace('m_binEncoder.encodeBin(','emitSplit(')
    seg=seg.replace('  unsigned ctxSplit =', '''  // Each of the split contexts is visited at most once on a node path.
  // Same split projection as final coding. Never mutate the estimator twice.
#if JVET_BJUT_ATG_E104
  e104::State local;
  if(quote){
    CHECK(m_path || isEncoding(),"Split prices only apply to an estimator");
    const unsigned ch=to_underlying(partitioner.chType);
    e104::enterNode(local, cs, partitioner, canSpl, cuRestrictedLeft[ch], cuRestrictedAbove[ch]);
    *quote=0;
  }
#endif
  const auto emitSplit=[&](unsigned bin,unsigned ctx){
#if JVET_BJUT_ATG_E104
    if(quote){
      struct Price : ProbModelTables {
        static int64_t read(unsigned row,unsigned bit){ return m_binFracBits[row].intBits[bit]; }
      };
      CHECK(ctx>=25,"Unexpected split context in E10.4");
      const auto &prob=static_cast<const CtxStore<BinProbModel_Std>&>(getCtx())[ctx];
      const unsigned row=local.request(ctx,prob.state_est(),prob);
      *quote+=Price::read(row,bin)-int64_t(prob.estFracBits(bin));
    }
#endif
    m_binEncoder.encodeBin(bin,ctx);
  };

  unsigned ctxSplit =''')
    put(p,s[:i]+seg+s[j:])
    put(enc/'SplitQuote.h',(T/'SplitQuote.h').read_text())
    patch(enc/'EncCu.h',[('#include "CABACWriter.h"','#include "CABACWriter.h"\n#if JVET_BJUT_ATG_E104\n#include "SplitQuote.h"\n#endif'),('    Ctx best;','''    Ctx best;
#if JVET_BJUT_ATG_E104
    e104::Level level;
#endif''')])
    patch(enc/'EncCu.cpp',[
    ('  m_CurrCtx->start = m_CABACEstimator->getCtx();','''  m_CurrCtx->start = m_CABACEstimator->getCtx();
#if JVET_BJUT_ATG_E104
  m_CurrCtx->level = {};
#endif'''),
    ('  m_CABACEstimator->split_cu_mode(split, *tempCS, partitioner);\n  uint64_t splitFracBits = m_CABACEstimator->getEstFracBits();','''#if JVET_BJUT_ATG_E104
  const int pricing=e104::priceMode();
  int64_t branch=0;
  m_CABACEstimator->split_cu_mode(split,*tempCS,partitioner,pricing?&branch:nullptr);
  uint64_t splitFracBits = e104::bill(m_CABACEstimator->getEstFracBits(),branch,pricing==4?2:0);
  int64_t descendants=0;
#else
  m_CABACEstimator->split_cu_mode(split, *tempCS, partitioner);
  uint64_t splitFracBits = m_CABACEstimator->getEstFracBits();
#endif'''),
    ('      xCompressCU(tempSubCS, bestSubCS, partitioner, newMaxCostAllowed);','''      xCompressCU(tempSubCS, bestSubCS, partitioner, newMaxCostAllowed);
#if JVET_BJUT_ATG_E104
      if(pricing==1)descendants+=m_CurrCtx->level.best;
#endif'''),
    ('  tempCS->fracBits += splitFracBits;','''#if JVET_BJUT_ATG_E104
  // Child bits already include the chosen corrections in feedback mode.
  m_CurrCtx->level.set(branch+descendants,true);
  if(pricing==2||pricing==3)splitFracBits=e104::bill(splitFracBits,branch,pricing);
#endif
  tempCS->fracBits += splitFracBits;'''),
    ('  m_CABACEstimator->split_cu_mode(CU_DONT_SPLIT, cs, partitioner);\n\n  cs.fracBits += m_CABACEstimator->getEstFracBits();   // split bits','''#if JVET_BJUT_ATG_E104
  int64_t leaf=0;
  const int pricing=e104::priceMode();
  m_CABACEstimator->split_cu_mode(CU_DONT_SPLIT,cs,partitioner,pricing?&leaf:nullptr);
  m_CurrCtx->level.set(leaf,false);
  cs.fracBits+=e104::bill(m_CABACEstimator->getEstFracBits(),leaf,pricing);
#else
  m_CABACEstimator->split_cu_mode(CU_DONT_SPLIT, cs, partitioner);
  cs.fracBits += m_CABACEstimator->getEstFracBits();
#endif'''),
    ('    if (r13ModeWon)\n    {','''#if JVET_BJUT_ATG_E104
    if(e104::priceMode()==1 && tempCS->cost!=MAX_DOUBLE){
      m_CurrCtx->level.compare(tempCS->cost+(encDbOpt?tempCS->costDbOffset:0),
                               bestCS->cost==MAX_DOUBLE?MAX_DOUBLE:bestCS->cost+(encDbOpt?bestCS->costDbOffset:0),
                               r13ModeWon, tempCS->slice->isIntra());
    }
#endif
    if (r13ModeWon)
    {'''),
    ('  m_CABACEstimator->getCtx() = m_CurrCtx->best;','''#if JVET_BJUT_ATG_E104
  if(e104::priceMode()==1)m_CurrCtx->level.finish(slice.isIntra(),partitioner.currDepth);
#endif
  m_CABACEstimator->getCtx() = m_CurrCtx->best;'''),
    ('      if (m_modeCtrl->useModeResult(encTestModeBase, tempCS, partitioner, false))\n      {','''      if (m_modeCtrl->useModeResult(encTestModeBase, tempCS, partitioner, false))
      {
#if JVET_BJUT_ATG_E104
        if(e104::priceMode()==1)m_CurrCtx->level.uncertain=true;
#endif''')])
if __name__=='__main__':inject()
