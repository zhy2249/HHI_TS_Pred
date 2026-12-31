from setup import *
def core():
 shutil.copyfile(lab/'pool.inc',base/'TQ18Search.h')
 patch('Lib/CommonLib/DepQuant.h',[pre('class DepQuant : public QuantRDOQ',guard('namespace tq18 { struct Paths; struct Word; }')),post('  virtual ~DepQuant();',guard('''  const tq18::Paths* tq18Alternatives() const;'''))])
 n='Lib/CommonLib/DepQuant.cpp'
 s=(ref/n).read_text()
 def edit(a,b):
  nonlocal s
  if s.count(a)!=1:raise ValueError(a,s.count(a))
  s=s.replace(a,b)
 def before(k,v):edit(k,guard(v)+'\n'+k)
 def after(k,v):edit(k,k+'\n'+guard(v))
 before('namespace DQIntern\n{','#include "TQ18Search.h"\n#include <memory>')
 before('class Quantizer\n{',(lab/'bank.inc').read_text())
 after('class CommonCtx\n{\npublic:','  TqColumn *tq18Column = nullptr;')
 for e,zero,extra in [('pqDataA.absLevel','decisionA','      col->add(decisionB, rdCostB, pqDataB.absLevel, m_stateId);\n'),('1','decisionZ','')]:
    k='    if (rdCostA < decisionA.rdCost)\n    {\n      decisionA.rdCost   = rdCostA;\n      decisionA.absLevel = '+e+';'
    before(k,'''    if (auto* col = m_commonCtx.tq18Column)
    {
      col->add(decisionA, rdCostA, pqDataA.absLevel, m_stateId);
'''+extra+'''      if (m_remRegBins < MAX_REG_BINS || spt == SCAN_ISCSBB || spt == SCAN_SOCSBB || m_numSigSbb)
        col->add('''+zero+''', rdCostZ, 0, m_stateId);
    }''')
 before('    if (rdCost < decision.rdCost)\n    {\n      decision.rdCost   = rdCost;\n      decision.absLevel = pqData.absLevel;', '    if (auto* col = m_commonCtx.tq18Column) col->add(decision, rdCost, pqData.absLevel, -1);')
 after('    int64_t rdCost = m_rdCost + m_sbbFracBits.intBits[0];','    if (auto* col = m_commonCtx.tq18Column) col->add(decision, rdCost, 0, skipOffset + m_stateId);')
 after('class DepQuant : private RateEstimator\n{\npublic:','''  std::unique_ptr<TqBank> tqBank;
  bool retain = false;
  bool extraBasis = false;''')
 before('  xDecide<qm>(scanInfo.spt, absCoeff, lastOffset(scanInfo.scanIdx, scanInfo.tuWidth, scanInfo.tuHeight, reverseLast),','''  if (qm == 1 && retain)
  {
    auto& col = tqBank->columns[scanInfo.scanIdx];
    col.base = decisions;
    col.n = 0;
    m_commonCtx.tq18Column = &col;
  }''')
 before('  //===== real init =====','''  m_commonCtx.tq18Column = nullptr;
  retain = compID == COMP_Y && isMTS(tu.mtsIdx[COMP_Y]) && tq18::eligible(tu) &&
           firstTestPos >= (CU::isIntra(*tu.cu) ? 15 : 6);
  if (retain && !tqBank) tqBank.reset(new TqBank);''')
 before('  //===== backward scanning =====','  const int originalEnd = decision.prevId;')
 after('  tu.lastPos[compID] = scanIdx - 1;','''  if (retain && originalEnd >= 0 && absSum > 0)
  {
    const auto orig = tq18::summarize(tu);
    const bool intra = CU::isIntra(*tu.cu);
    const int slot = tu.mtsIdx[COMP_Y]-MtsType::MTS_1;
    if (orig.active(intra))
    {
      // Keep the ordinary winner if it already sends the desired answer.
      if (tq18::plan(orig,intra,slot).length >= 0 && tq18::replacement(orig,intra,slot)==extraBasis)
      {
        tq18::Word w;
        std::memcpy(w.q,qCoeff,numCoeff*sizeof(TCoeff));
        w.sum=absSum; w.last=tu.lastPos[compID]; w.score=trellisPrice(ctx,orig,intra,slot,minPathCost);
        tqBank->pool.add(w,numCoeff);
      }
      else tqBank->finish(tu,ctx,tCoeff,tuPars.m_scanId2BlkPos,m_trellis,firstTestPos,originalEnd,extraBasis);
      if (tqBank->pool.count) tqBank->pool.words[0].install(tu,absSum);
      else
      {
        std::memset(qCoeff,0,numCoeff*sizeof(TCoeff));
        tu.lastPos[compID]=-1; absSum=0;
      }
    }
  }'''.replace('trellisPrice(ctx,orig,intra,slot,minPathCost)','minPathCost + ctx.getFracBitsAcess().getFracBitsArray(Ctx::MTSIdx(intra ? int(orig.mass>6)+int(orig.mass>32) : 0)).intBits[1] + (int64_t(tq18::plan(orig,intra,slot).length)<<SCALE_BITS)'))
 after('DepQuant::~DepQuant() { delete static_cast<DQIntern::DepQuant *>(p); }','''
const tq18::Paths* DepQuant::tq18Alternatives() const
{
  const auto& b = static_cast<const DQIntern::DepQuant*>(p)->tqBank;
  return b && b->pool.count == 2 ? &b->pool : nullptr;
}''')
 before('  const bool preferDQ = true;   // set to false if normal RDOQ should be used','''  auto &engine=*static_cast<DQIntern::DepQuant*>(p);
  if (engine.tqBank && !engine.extraBasis) engine.tqBank->pool.clear();''')
 (S/n).write_text(s)
def owners():
 x=(P(os.environ['P8'])/'owners.py').read_text()
 x=x[x.index('def apply():'):x.index("if __name__")].replace('JVET_BJUT_DQ8','JVET_BJUT_TQ18').replace('Dq8Retention.h','TQ18Search.h').replace('Dq8::','tq18::').replace('dq8Word','tqWord').replace('retainedPaths','tq18Alternatives').replace('::rerank','::refine')
 x=x.replace(" patch('Lib/EncoderLib/IntraSearch.cpp',edits)",''' q='  bitEst->mts_idx(tu, cuCtx);'
 v=(ref/'Lib/EncoderLib/IntraSearch.cpp').read_text().replace(q,'  bitEst->mts_idx(tu, cuCtx, true);')
 for a,b in edits:
    assert v.count(a)==1,a
    v=v.replace(a,b)
 (S/'Lib/EncoderLib/IntraSearch.cpp').write_text(v)''').replace(" patch('Lib/EncoderLib/InterSearch.cpp',edits)",''' edits.append(('  bitEst->mts_idx(tu, cuCtx);','  bitEst->mts_idx(tu, cuCtx, true);'))
 patch('Lib/EncoderLib/InterSearch.cpp',edits)''')
 x=x.replace('trType != MtsType::SKIP && !tu.noResidual','isMTS(trType) && !tu.noResidual').replace('tr != MtsType::SKIP && !tu.noResidual','isMTS(tr) && !tu.noResidual')
 exec(x+'\napply()',globals())
if __name__=='__main__':setup();core();owners()
