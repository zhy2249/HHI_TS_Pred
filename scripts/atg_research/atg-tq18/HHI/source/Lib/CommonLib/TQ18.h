#pragma once
#include "UnitTools.h"
#include <cstdio>
#if JVET_BJUT_TQ18 == 2
#include "TQ18Matrices.h"
#endif
#include <cstdint>
// Call after MTS eligibility and transform type checks.
// "slot" uses 0..5, not the numeric MtsType value. No bitstream operations here.
namespace tq18 {
struct Summary {
 unsigned K = 0, mass = 0, s = 0, h = 0;
 // absolute coefficient magnitude at grouped scan position j. Zero terms may be skipped.
 constexpr void add(unsigned j,unsigned m){
   K += (m!=0); mass+=m;
   if(m&1u){ s ^= 1u << (j&1u); h ^= 1u+j%3u; }
 }
 constexpr unsigned count(bool intra) const {return !intra ? 4u : mass>32 ? 6u : mass>6 ? 4u : 1u;}
 constexpr bool active(bool intra) const {return K >= (intra ? 16u : 7u);}
 constexpr unsigned answer(bool intra)const{return intra ? (s^h) : (h>>1) | ((h&1u)<<1);}
};
struct Suffix { int length;unsigned value; };
constexpr Suffix plan(const Summary& a,bool intra,unsigned slot) {
 const auto n=a.count(intra);
 if(slot>=n)return {-1,0};
 if(a.active(intra)){
   const auto b=a.answer(intra);
   if((slot<4 ? slot : slot-2)!=b)return {-1,0};
   return {int(n==6 && b>=2),unsigned(slot>=4)};
 }
 if(n==1)return {0,0};
 return n==6 && slot>=2 ? Suffix{3,slot+2} : Suffix{2,slot};
}
inline bool eligible(const TransformUnit &tu)
{
  const auto &s = *tu.cs->slice;
  const auto &b = tu.blocks[COMP_Y];
  const int limit = CU::isIntra(*tu.cu) ? 32 : 16;
  return s.m_depQuantEnabledIdc == 1 && !s.m_signDataHidingEnabledFlag && !s.m_explicitScalingListUsed &&
         s.m_sps->m_bitDepths[ChannelType::LUMA] == 10 && !tu.cu->sbtInfo && !CU::isIBC(*tu.cu) &&
         b.width >= 4 && b.height >= 4 && b.width <= limit && b.height <= limit &&
         TU::getDelayedSignCoding(tu, COMP_Y);
}

inline Summary summarize(const TransformUnit &tu)
{
  Summary a;
  const auto &b = tu.blocks[COMP_Y];
  const auto *p = g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(b.width)][gp_sizeIdxInfo->idxFrom(b.height)];
  const auto *q = tu.getCoeffs(COMP_Y).buf;
  for (int j = 0; j <= tu.lastPos[COMP_Y]; ++j)
    a.add(j, unsigned(std::abs(q[p[j].idx])));
  return a;
}

inline bool replacement(const Summary &a, bool intra, int t)
{
#if JVET_BJUT_TQ18 == 2
  return a.active(intra) && tq16::select(intra,t,a.s) != tq16::Atom::unchanged;
#else
  return false;
#endif
}

inline void record(const Summary &a, bool intra, int t)
{
  struct Usage
  {
    unsigned long long hidden = 0, changed = 0, tag = 0;
    ~Usage()
    {
      std::fprintf(stderr, "%s hidden=%llu changed=%llu check=%llx\n", TQ18_NAME, hidden, changed, tag);
    }
  };
  static thread_local Usage stats;
  ++stats.hidden;
  stats.changed += replacement(a,intra,t);
  stats.tag += (a.K * 257u + a.mass) * 128u + 16u*t + a.s*4u + a.h;
}
} // namespace tq18
