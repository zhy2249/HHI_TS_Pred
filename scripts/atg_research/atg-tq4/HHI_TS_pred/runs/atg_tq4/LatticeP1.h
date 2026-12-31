#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/TrQuant.h"
#include <algorithm>
#include <cmath>
#include <cstdint>

// TQ4-P1. Every label has a unique synthesis centre, including the entry pulse.
// The flag is transmitted; the encoder's multiplier is never used at the decoder.
namespace tq4 {
inline bool signalled(const CodingStructure& cs) {
  return cs.sps->m_tq4P1 && cs.slice->isIntra() && cs.slice->m_depQuantEnabledIdc == 1
      && !cs.slice->m_explicitScalingListUsed && !cs.slice->m_signDataHidingEnabledFlag
      && cs.sps->m_bitDepths[ChannelType::LUMA] == 10
      && cs.sps->getMaxLog2TrDynamicRange(ChannelType::LUMA) == 15;
}
inline bool applies(const TransformUnit& tu, CompID c, const QpParam& qp) {
  if(c!=COMP_Y || tu.mtsIdx[c]==MtsType::SKIP || !signalled(*tu.cs)) return false;
  const auto& b=tu.blocks[c];
  const int q=qp.Qp(false)+1;
  return b.width>=4 && b.width<=32 && b.height>=4 && b.height<=32 && q>=0 && q<=76;
}
inline uint8_t& flag(const TransformUnit& tu) {
  return tu.cs->picture->m_tq4Flags[CU::getCtuAddr(*tu.cu)];
}
inline bool choose(const TransformUnit& tu, CompID c, const QpParam& qp, double lambda) {
  if(!applies(tu,c,qp)) return false;
  uint8_t& state=flag(tu);
  if(state>1) {
    // The first applicable luma search fixes the entire CTU. Later branches
    // (including zero-CBF decisions) cannot change its interpretation.
    state=uint8_t(lambda < std::exp2((qp.Qp(false)-3.)/3.-4.));
  }
  return state==1;
}
struct Lattice {
  int shift=0,coeff=0,gap=0;
  double factor=0;
  bool use=false;
  int scale(int k) const {
    const int64_t a=int64_t(k)*coeff;
    return int(shift>0 ? (a+(1LL<<(shift-1)))>>shift : a*(1LL<<(-shift)));
  }
  void init(const TransformUnit& tu, const QpParam& qp) {
    const int q=qp.Qp(false)+1;
    const int norm=TU::needsSqrt2Scale(tu,COMP_Y);
    int t=getTransformShift(10,tu.blocks[COMP_Y].size(),15);
    shift=7+norm-t-q/6;
    coeff=g_invQuantScales[norm][q%6];
    gap=scale(1);
  }
  void begin(const TransformUnit& tu, CompID c, const QpParam& qp, double lambda) {
    use=choose(tu,c,qp,lambda);
    if(!use) return;
    init(tu,qp);
    int t=getTransformShift(10,tu.blocks[c].size(),15);
    factor=std::ldexp(1.,SCALE_BITS+int(TU::needsSqrt2Scale(tu,c))-2*t)/lambda;
  }
  int project(int mag,int k,bool entry) const {
    const int mult=entry?4:(k==2?2:1);
    return std::max(1,mag-((mult*gap+8)>>4));
  }
  int64_t delta(int a,int k,bool entry) const {
    const int c=scale(k),w=(k<64?63/k:0);
    const int y=std::min(32767,int((int64_t(1024-w)*c+int64_t(w)*scale(k+1))>>10));
    const int v=project(y,k,entry);
    return std::llround(factor*double(v)*(v-2.*a));
  }
};
}
