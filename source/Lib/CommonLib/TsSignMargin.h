#pragma once
#include "CodingStructure.h"
#include "Contexts.h"
#include "TsSignMarginTable.h"
#if JVET_BJUT_TS_R56
#include "TsSignMarginFast.h"
#endif
#include <algorithm>
#include <array>
#include <cstdlib>

namespace TsSignMargin
{
inline bool relative(const TransformUnit &tu)
{
#if JVET_BJUT_TS_R72
#if JVET_BJUT_TS_R79
  if(tu.cs->sps->m_tsPictureSignChoice)return tu.cu->slice->m_tsUseRelativeSign;
#endif
  return tu.cs->sps->m_tsRelativeSign;
#else
  (void)tu;return false;
#endif
}
inline unsigned encodeMask()
{
  const char *s=std::getenv("TS_R48_MODE");
  if(!s)return 0;
  CHECK(s[0]<'0' || s[0]>'3' || s[1],"TS_R48_MODE expects 0, 1, 2 or 3");
  return unsigned(s[0]-'0');
}
inline bool enabled(const TransformUnit &tu,CompID c)
{
  return (tu.cs->sps->m_tsSignMarginMask & (c==COMP_Y?1:2))!=0 && tu.cs->sps->m_bitDepths[toChannelType(c)]<=12;
}
inline unsigned family(const TransformUnit &tu,CompID c,bool larger)
{
  return unsigned(larger)+2*unsigned(tu.cu->predMode==MODE_INTRA)+4*unsigned(c!=COMP_Y);
}
inline unsigned ctxId(const TransformUnit &tu,CompID c,bool larger)
{
  return Ctx::SignPredFlag[to_underlying(toChannelType(c))]((tu.cu->predMode==MODE_INTRA?0:2)+unsigned(larger));
}
inline unsigned bucket(uint64_t a,uint64_t b){return a?1+unsigned(15*a/(a+b)):0;}

struct PatternLoss
{
  static constexpr int maxSamples=2*SIGN_PRED_MAX_BUF_SIZE;
  std::array<std::array<uint16_t,maxSamples>,1<<SIGN_PRED_MAX_NUM> samples;
  int first=0,last=0;
  template<class Costs> unsigned confidence(const Costs &cost,unsigned start,unsigned length,unsigned f,bool useRelative,unsigned bestPattern) const
  {
#if JVET_BJUT_TS_R72
    if(useRelative)return TsRelativeSign::classify(cost,start,length,f,std::min(2,floorLog2(length)-1),bestPattern,TsSignMarginFast::checking());
#else
    (void)useRelative;
#endif
#if JVET_BJUT_TS_R56
    const auto &shape=TsSignMarginFast::shapes[f][std::min(2,floorLog2(length)-1)];
    if(shape.uniform && !TsSignMarginFast::checking())return 0;
#else
    (void)f;
#endif
    // Both callers already selected the minimum packed (cost, pattern)
    // in this prefix. Only the opposite sign's half still needs a scan.
    const unsigned half = length / 2;
    const auto opposite = cost.begin() + (bestPattern < start + half ? start + half : start);
    const unsigned lower = cost[bestPattern];
    const unsigned higher = *std::min_element(opposite, opposite + half);
    const unsigned l=lower>>SIGN_PRED_MAX_NUM,h=higher>>SIGN_PRED_MAX_NUM;
    const uint64_t gap=h-l;
    const unsigned scaled=bucket(2*(last-first)*gap,h+l+2)/4;
#if JVET_BJUT_TS_R56
    if(!shape.pair[scaled] && !TsSignMarginFast::checking())return scaled;
#endif
    const unsigned mask=(1<<SIGN_PRED_MAX_NUM)-1;
    const auto &u=samples[lower&mask],&v=samples[higher&mask];uint64_t power=0;
    for(int j=first;j<last;++j){int64_t delta=int(v[j])-int(u[j]);power+=delta*delta;}
    const unsigned full=scaled+4*(bucket(gap*gap,power)/4);
#if JVET_BJUT_TS_R56
    if(TsSignMarginFast::checking()){
      const unsigned fast=shape.uniform?0:!shape.pair[scaled]?scaled:full;
      const auto &row=offsets[f][std::min(2,floorLog2(length)-1)];
      CHECK(row[fast]!=row[full],"short-circuited residual sign probability differs");
      return fast;
    }
#endif
    return full;
  }
};
// Used consecutively by the native cost computation and the sign interpreter
// on the same worker. No probabilities or picture history live in this buffer.
inline thread_local PatternLoss scratch;

inline unsigned raw(unsigned p,int h)
{
#if JVET_BJUT_TS_R56
  if(h>=-255 && h<=255 && TsSignMarginFast::slots[h+255]){
    const unsigned q=TsSignMarginFast::states[TsSignMarginFast::slots[h+255]][p>>6];
    if(!TsSignMarginFast::checking())return (q>>6)==(p>>6)?p:q;
    const unsigned n=2*(p>>6)+1,a=n*(256+h),den=a+(1024-n)*(256-h);
    CHECK(q!=std::clamp(unsigned((uint64_t(32768)*a+den/2)/den),1u,32767u),"precomputed sign partition differs");
    return (q>>6)==(p>>6)?p:q;
  }
#endif
  const unsigned n=2*(p>>6)+1;
  const unsigned a=n*(256+h),den=a+(1024-n)*(256-h);
  const unsigned q=std::clamp(unsigned((uint64_t(32768)*a+den/2)/den),1u,32767u);
  return (q>>6)==(p>>6)?p:q;
}
template<class F> inline auto partition(Ctx &ctx,unsigned id,int h,F operation)
{
  if(!h)return operation();
  auto &m=const_cast<BinProbModel_Std&>(static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id]);
  const unsigned p=m.state(),q=raw(p,h);
  if(q==p)return operation();
  const uint8_t weight=m.getAdaptRateWeight();
  const auto before=m.getStateUsed();
  m.setAdaptRateWeight(18);m.setStateUsed({uint16_t(q),uint16_t(q)});
  // Core decoder and final writer always advance once. The caller that uses
  // a frozen bit estimator must use an unmodified estimate or restore the
  // effective state from its snapshot as well.
  try{
    auto result=operation();
    m.setAdaptRateWeight(weight);return result;
  }catch(...){m.setAdaptRateWeight(weight);m.setStateUsed(before);throw;}
}
inline int shift(unsigned f,unsigned length,unsigned cls,bool useRelative)
{
#if JVET_BJUT_TS_R72
  if(useRelative)return TsRelativeSign::offsets[f][std::min(2,floorLog2(length)-1)][cls];
#else
  (void)useRelative;
#endif
  return offsets[f][std::min(2,floorLog2(length)-1)][cls];
}
struct Reader
{
  void *context=nullptr;
  unsigned (*consume)(void*,const TransformUnit&,CompID,unsigned,unsigned,unsigned)=nullptr;
};
inline thread_local Reader reader;
}
