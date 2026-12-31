from anchors import *
def patchdq(source):
 s='#include "DQTrace.h"\n'+source
 def put(k,v):
    nonlocal s
    assert s.count(k)==1,(s.count(k),k)
    s=s.replace(k,v)
 def after(k,v):put(k,k+'\n'+v)
 def before(k,v):put(k,v+'\n'+k)
 before('  static const Decision s_startDec[3][16] = {','''  inline void note(Decision&dst,int64_t cost,int from,int level,int kind,int rem=-1,int rice=-1){
   auto*t=ret::active;
   if(!t||t->all||t->want>=0||cost>=ret::absent)return;
   int to=static_cast<int>(&dst-static_cast<Decision*>(t->start));
   ret::require(to>=0&&to<4,100);
   t->arcs.push_back({t->sj,to,from,level,kind,rem,rice,cost,0});
  }''')
 before('class State\n{','inline void note(Decision&,int64_t,int,int,int,int,int);')
 k='    if (rdCostA < decisionA.rdCost)'
 assert s.count(k)==2
 p=s.index(k);q=s.index(k,p+1)
 for off,z,plus in [(q,'decisionZ',''),(p,'decisionA','    note(decisionB,rdCostB,m_stateId,pqDataB.absLevel,1,m_remRegBins,m_goRicePar);\n')]:
    s=s[:off]+'''    note(decisionA,rdCostA,m_stateId,pqDataA.absLevel,1,m_remRegBins,m_goRicePar);
'''+plus+'''    if(m_remRegBins<MAX_REG_BINS||spt==SCAN_ISCSBB||spt==SCAN_SOCSBB||m_numSigSbb)
      note('''+z+''',rdCostZ,m_stateId,0,0,m_remRegBins,m_goRicePar);
'''+s[off:]
 k='    if (rdCost < decision.rdCost)'
 a=s.index(k,s.index('inline void checkRdCostStart'));b=s.index(k,a+1)
 s=s[:b]+'    note(decision,rdCost,skipOffset+m_stateId,0,3,-1,-1);\n'+s[b:]
 s=s[:a]+'    note(decision,rdCost,-1,pqData.absLevel,2,-1,-1);\n'+s[a:]
 before('  xDecide<qm>(scanInfo.spt, absCoeff, lastOffset(scanInfo.scanIdx, scanInfo.tuWidth, scanInfo.tuHeight, reverseLast),','  if(ret::active){ret::active->start=decisions;ret::active->sj=scanInfo.scanIdx;}')
 after('              decisions, quantCoeff);','''  if(ret::active && ret::active->want>=0 && ret::active->inject.j==int(scanInfo.scanIdx)){
    const auto &e=ret::active->inject;
    ret::require(decisions[e.to].rdCost==e.cost-e.gap,108);
    decisions[e.to]={e.cost,e.a,e.from};
  }''')
 before('  const TCoeff defaultQuantisationCoefficient = (TCoeff)m_quant.getQScale();','  const int fullStart=firstTestPos;')
 before('  if (firstTestPos < 0)\n  {\n    return;','  if(ret::active){if(ret::active->all)firstTestPos=fullStart;ret::active->first=firstTestPos;}')
 before('  //===== find best path =====','  if(ret::active)ret::Run(tu,tCoeff,tuPars.m_scanId2BlkPos,*ret::active).account(m_trellis);')
 after('  tu.lastPos[compID] = scanIdx - 1;', '''  if(!ret::active&&compID==COMP_Y&&absSum&&width<=32&&height<=32&&width>=4&&height>=4&&qmethod==1&&!enableScalingLists){
    ret::tap().notice(tu,cQP,qCoeff,tCoeff,ctx,lambda);
  }''')
 before('template<int qm> void DepQuant::xDecide(const ScanPosType spt, const TCoeff absCoeff, const int lastOffset,','''} // namespace DQIntern
#include "ledger.inc"
namespace DQIntern {''')
 return s
if __name__=='__main__':
 s=patchdq((S/'CommonLib/DepQuant.cpp').read_text());(R/'Probe_DepQuant.cpp').write_text(s);print(len(s))
