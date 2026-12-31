from ref import *
import shutil
HH=R/'DQ8/HHI'
def patch(file,edits):
 p=HH/'source'/file
 s=(W/'source'/file).read_text()
 for a,b in edits:
    if s.count(a)!=1:raise ValueError((file,a,s.count(a)))
    s=s.replace(a,b)
 if not p.exists()or s!=p.read_text():p.write_text(s)
def init():
 if not (HH/'source').exists():
    HH.mkdir(exist_ok=True,parents=True)
    for k in ['cfg','source','thirdparty','cmake','models','tests']:shutil.copytree(W/k,HH/k)
    for k in ['CMakeLists.txt','CMakePresets.json','README.md','COPYING']:shutil.copyfile(W/k,HH/k)
    shutil.copyfile(E.parents[1]/'Makefile',HH/'Makefile')
    (HH/'scripts').mkdir(exist_ok=True)
    for p in (W/'scripts').glob('ts_*test.cpp'):shutil.copyfile(p,HH/'scripts'/p.name)
 c='#define CABAC_RETRAINED_INIT 1'
 patch('Lib/CommonLib/TypeDef.h',[(c,c+'''

// DQ8-R1: encoder-only reranking. 0 = retrained Current, 1 = DQ8-R1.
#ifndef JVET_BJUT_DQ8
#define JVET_BJUT_DQ8 1
#endif
#if JVET_BJUT_DQ8 != 0 && JVET_BJUT_DQ8 != 1
#error "JVET_BJUT_DQ8 must be 0 or 1"
#endif''')])
 f='  TsFixedPrediction::announce();'
 patch('App/EncoderApp/encmain.cpp',[(f,f+'''
#if JVET_BJUT_DQ8
  fprintf(stderr, "EXPERIMENT: DQ8-R1 encoder; four terminals; K>=8; extra<=8; unchanged syntax\\n");
#endif''')])
 patch('Lib/CommonLib/DepQuant.h',[('class DepQuant : public QuantRDOQ','''#if JVET_BJUT_DQ8
namespace Dq8 { struct Word; struct Paths; }
#endif

class DepQuant : public QuantRDOQ'''),('  virtual ~DepQuant();','''  virtual ~DepQuant();
#if JVET_BJUT_DQ8
  // Valid only until the next quantization on this instance.
  const Dq8::Paths* retainedPaths() const;
#endif''')])
 shutil.copyfile(R/'Dq8Retention.h',HH/'source/Lib/CommonLib/Dq8Retention.h')
def qcore():
 n='Lib/CommonLib/DepQuant.cpp'
 src=(W/'source'/n).read_text()
 edits=[]
 def before(k,v):edits.append((k,'#if JVET_BJUT_DQ8\n'+v+'\n#endif\n'+k))
 def after(k,v):edits.append((k,k+'\n#if JVET_BJUT_DQ8\n'+v+'\n#endif'))
 before('namespace DQIntern\n{','#include "Dq8Retention.h"\n#include <memory>\n')
 k='class Quantizer\n{'
 edits.append((k,(R/'trellis.inc').read_text()+'\n'+k))
 after('class CommonCtx\n{\npublic:','  Dq8Column* dq8Column = nullptr;')
 for key,zero,extra in [('A','decisionA','      col->add(decisionB, rdCostB, pqDataB.absLevel, m_stateId);\n'),('Z','decisionZ','')]:
    old=('    if (rdCostA < decisionA.rdCost)\n    {\n      decisionA.rdCost   = rdCostA;\n      decisionA.absLevel = '+('pqDataA.absLevel;'if key=='A'else'1;'))
    before(old,'''    if (auto* col = m_commonCtx.dq8Column)
    {
      col->add(decisionA, rdCostA, pqDataA.absLevel, m_stateId);
'''+extra+'''      // No explicit zero edge if significance is inferred.
      if (m_remRegBins < MAX_REG_BINS || spt == SCAN_ISCSBB || spt == SCAN_SOCSBB || m_numSigSbb)
        col->add('''+zero+''', rdCostZ, 0, m_stateId);
    }''')
 before('    if (rdCost < decision.rdCost)\n    {\n      decision.rdCost   = rdCost;\n      decision.absLevel = pqData.absLevel;', '    if (auto* col = m_commonCtx.dq8Column) col->add(decision, rdCost, pqData.absLevel, -1);')
 after('    int64_t rdCost = m_rdCost + m_sbbFracBits.intBits[0];','    if (auto* col = m_commonCtx.dq8Column) col->add(decision, rdCost, 0, skipOffset + m_stateId);')
 after('class DepQuant : private RateEstimator\n{\npublic:','''  std::unique_ptr<Dq8Bank> bank;
  bool retain = false;''')
 before('  xDecide<qm>(scanInfo.spt, absCoeff, lastOffset(scanInfo.scanIdx, scanInfo.tuWidth, scanInfo.tuHeight, reverseLast),','''  m_commonCtx.dq8Column = nullptr;
  if (qm == 1 && retain && bank->collect)
  {
    auto& col = bank->columns[scanInfo.scanIdx];
    col.base = decisions;
    col.count = 0;
    m_commonCtx.dq8Column = &col;
  }''')
 before('  //===== real init =====','''  retain = compID == COMP_Y && qmethod == 1 && !enableScalingLists && !tu.cs->slice->m_explicitScalingListUsed &&
           !tu.cs->slice->m_signDataHidingEnabledFlag && tu.mtsIdx[compID] != MtsType::SKIP &&
           width>=4 && height>=4 && width<=32 && height<=32 && TU::getDelayedSignCoding(tu,compID);
  if (retain)
  {
    if (!bank) bank.reset(new Dq8Bank);
    bank->collect = firstTestPos >= Dq8::minNonzero - 1;
  }''')
 before('  //===== backward scanning =====','  const int originalEnd = decision.prevId;')
 after('  tu.lastPos[compID] = scanIdx - 1;','''  if (retain && originalEnd >= 0 && absSum > 0)
    bank->finish(tu, tCoeff, tuPars.m_scanId2BlkPos, m_trellis, firstTestPos, originalEnd, absSum);''')
 after('DepQuant::~DepQuant() { delete static_cast<DQIntern::DepQuant *>(p); }','''
const Dq8::Paths* DepQuant::retainedPaths() const
{
  const auto& bank = static_cast<const DQIntern::DepQuant*>(p)->bank;
  return bank && bank->pool.count > 1 ? &bank->pool : nullptr;
}''')
 after('  tu.lastPos[compID] = -1;\n\n  const bool preferDQ = true;','  DUMMY')
 edits[-1]=('  const bool preferDQ = true;', '''#if JVET_BJUT_DQ8
  if (auto& b = static_cast<DQIntern::DepQuant*>(p)->bank) b->pool.count = 0;
#endif
  const bool preferDQ = true;''')
 patch(n,edits)
if __name__=='__main__':init();qcore()
