#pragma once
#include "CodingStructure.h"
#include "UnitTools.h"
#include "TsTerminalSign.h"
#include <vector>

namespace TsTerminalRefine
{
inline unsigned option()
{
  static const unsigned mode=[](){
    const char *s=std::getenv("TS_R54_REFINE");
    if(!s)return 0u;
    CHECK(s[0]<'0' || s[0]>'3' || s[1],"TS_R54_REFINE expects 0/1/2/3");
    return unsigned(s[0]-'0');
  }();
  return mode;
}
inline bool enabled(){return option()!=0;}
inline unsigned picturePhase()
{
  static const unsigned phase=[](){
    const char *s=std::getenv("TS_R57_PHASE");
    if(!s)return 0u;
    CHECK(s[0]<'0' || s[0]>'2' || s[1],"TS_R57_PHASE expects 0 all, 1 intra, or 2 inter");
    return unsigned(s[0]-'0');
  }();return phase;
}
#if JVET_BJUT_TS_R58
inline unsigned referencePolicy()
{
  static const unsigned mode=[](){
    const char *s=std::getenv("TS_R58_POLICY");if(!s)return 0u;
    CHECK(s[0]<'0' || s[0]>'4' || s[1],"TS_R58_POLICY expects 0 display, 1 filtered, 2 reference-safe, 3 Pareto, or 4 display-safe");
    return unsigned(s[0]-'0');
  }();return mode;
}
#endif
inline bool limitToSignBit()
{
  static const bool on=[](){
    const char *s=std::getenv("TS_R59_BUDGET");
    if(!s)return false;
    CHECK((s[0]!='0' && s[0]!='1') || s[1],"TS_R59_BUDGET expects 0 or 1");
    return s[0]=='1';
  }();
  return on;
}
struct Proposal
{
  const TransformUnit *owner=nullptr;
  std::vector<std::pair<int,TCoeff>> edits;
  TCoeff absSum=0;
};
inline thread_local Proposal proposal;

template<class Terminal,class Scan> void retain(const TransformUnit &tu,CompID c,int anchor,int count,
                                               const Terminal *states,const Scan *scan,const TCoeff *source,
                                               const TCoeff *q,TCoeff sum,int last,int maxScan)
{
  if(c!=COMP_Y || !enabled() || anchor<0 || last<=0 || tu.jointCbCr || !tu.cu->slice->m_depQuantEnabledIdc ||
     tu.cu->slice->m_signDataHidingEnabledFlag || !TU::getDelayedSignCoding(tu,c))return;
#if JVET_BJUT_TS_R52
  if(tu.cs->sps->m_tsTerminalSign)return;
#endif
  const unsigned phase=picturePhase();
  if(phase && (phase==1)!=tu.cu->slice->isIntra())return;
  const auto alt=TsTerminalSign::choose(tu.cu->slice->m_depQuantEnabledIdc,count,source[0]<0,states);
  if(alt.state<0 || alt.state==anchor)return;
  if(limitToSignBit() && states[alt.state].rdCost>states[anchor].rdCost+TsTerminalSign::oneBit)return;
  proposal.edits.clear();int id=alt.state,altLast=-1;TCoeff altSum=0;
  for(int i=0;id>=0 || i<=last;++i)
  {
    CHECK(i>maxScan,"terminal refinement left its native trellis");
    const int pos=scan[i].idx;TCoeff value=0;
    if(id>=0){
      const auto &v=states[i*(count<<1)+id];
      value=source[pos]<0?-v.absLevel:v.absLevel;id=v.prevId;
      if(value)altLast=i;
    }
    altSum+=std::abs(value);
    if(value!=q[pos])proposal.edits.emplace_back(pos,value);
  }
  if(altLast!=last || proposal.edits.empty())return;
  if(CU::isIntra(*tu.cu) && TU::isMTSAllowed(tu,c) &&
      ((sum>MTS_TH_COEFF[0])!=(altSum>MTS_TH_COEFF[0]) || (sum>MTS_TH_COEFF[1])!=(altSum>MTS_TH_COEFF[1])))return;
  proposal.owner=&tu;proposal.absSum=altSum;
}
}
