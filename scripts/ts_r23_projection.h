// Use only in a private Current decoder. Aggregate per picture, channel and support level.
#pragma once
#include "CommonLib/TsNonemptySupport.h"
#include <cmath>
#include <cinttypes>
#include <map>

namespace TsR23
{
using TsNonemptySupport::Distribution;
#ifdef TS_R24_ODDS_CENTER
constexpr auto strength=TsNonemptySupport::Strength::OddsCenter;
#else
constexpr auto strength=TsNonemptySupport::Strength::Full;
#endif
struct Totals
{
  uint64_t groups=0,last=0,bins=0,changed=0,a=0,b=0;
  double expected=0,adjustedExpected=0,normal=0,penalty=0;
};
struct Results
{
  int poc=-1,comp=0;
  std::map<std::array<int,3>,Totals> cells;
  std::array<unsigned,4> witnesses{};
  void flush()
  {
    for(const auto &item:cells)
    {
      const auto &k=item.first; const auto &v=item.second;
      std::fprintf(stderr,"R23_C %d %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
         " %" PRIu64 " %" PRIu64 " %.15g %.15g %.15g %.15g\n",poc,k[0],k[1],k[2],v.groups,v.last,v.bins,
         v.changed,v.a,v.b,v.expected,v.adjustedExpected,v.normal,v.penalty);
    }
    cells.clear();
  }
  ~Results(){flush();}
};
inline thread_local Results results;

struct Prefix
{
  Distribution path;
  bool done=true;
  unsigned a=0,b=0,changed=0,scope=0;
  void reset() { done=path.size==0; a=b=changed=0; }
  void check(int i,unsigned id,const Ctx &ctx) const
  {
    if(done) { return; }
    const auto &live=static_cast<const CtxStore<BinProbModel_Std> &>(ctx)[id];
    CHECK(i<0 || i>=path.size || id!=path.base+path.slot[i] || live.state()!=path.nativeState[i] ||
          live.estFracBits(0)!=Distribution::price(path.nativeState[i],false),"R23 all-zero state or slot mismatch");
#ifdef TS_RD_RECODE
    if(i+1<path.size && path.nativeState[i]!=path.adjustedState[i])
      TsWire::trace.offer(scope,id,path.nativeState[i],path.adjustedState[i]);
#endif
  }
  void accept(int i,bool bit,int level)
  {
    if(done) { return; }
    const bool end=i+1==path.size;
    if(!end)
    {
      a+=Distribution::price(path.nativeState[i],bit);
      b+=Distribution::price(path.adjustedState[i],bit);
      changed+=path.adjustedState[i]!=path.nativeState[i];
    }
    if(!bit) { CHECK(end,"Empty significant group");return; }
    done=true;
    double lastMass=1.;
    for(int j=0;j<path.size-1;++j) { lastMass*=1.-double(Distribution::unit(path.nativeState[j]))/32768; }
    const double alpha=double(path.terminal)/32768;
    const double z=1.-(1.-alpha)*lastMass;
    auto &v=results.cells[{results.comp,level,path.size}];
    ++v.groups;v.last+=end;v.bins+=end?i:i+1;v.changed+=changed;v.a+=a;v.b+=b;
    v.expected+=lastMass;v.adjustedExpected+=alpha*lastMass/z;
    v.normal-=std::log2(z);v.penalty+=end?std::log2(alpha):0.;
    auto &samples=results.witnesses[2*level+int(end)];
    if(samples<12)
    {
      ++samples;
      std::fprintf(stderr,"R23_V %d %d %d %u %u %u",level,path.size,i,a,b,path.terminal);
      for(int j=0;j<path.size;++j)
        std::fprintf(stderr," %d %d %u %u %u %u",int(path.nativeState[j]),int(path.adjustedState[j]),
          Distribution::price(path.nativeState[j],false),Distribution::price(path.nativeState[j],true),
          Distribution::price(path.adjustedState[j],false),Distribution::price(path.adjustedState[j],true));
      std::fputc('\n',stderr);
    }
  }
};

inline thread_local Prefix group,coeff;
inline thread_local bool enabled=false,switched=false;
inline void begin(const TransformUnit &tu,CompID comp,CoeffCodingContext &geo,const Ctx &ctx)
{
  if(results.poc!=tu.cu->slice->m_poc) { results.flush();results.poc=tu.cu->slice->m_poc; }
  results.comp=int(comp);
  enabled=geo.bdpcm()==BdpcmMode::NONE && geo.maxLog2TrDRange()==15;
  CHECK(tu.cs->sps->m_tsIntervalRank || TsFixedPrediction::mode()!=1,"R23 expects Current semantics");
  switched=CoeffCodingContext::getSwitchCondition(*tu.cu,toChannelType(comp));
  group.scope=1;group.path.size=0;
  if(enabled) { group.path.prepare(geo.lastSubSet()+1,TsNonemptySupport::contextBase(switched,true),1,ctx,[](int){return 0;},strength); }
  group.reset();
}
inline void beginCoeffs(CoeffCodingContext &geo,const TCoeff *q,const Ctx &ctx)
{
  coeff.scope=2;coeff.path.size=0;
  if(enabled) { TsNonemptySupport::coefficientPath(coeff.path,geo,q,switched,ctx,geo.remRegBins,strength); }
  coeff.reset();
}
} // namespace TsR23
