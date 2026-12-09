// Independent, synchronized probability banks on the immutable Current trajectory.
#pragma once
#include "CommonLib/TsR17Prefix.h"
#include <map>

namespace R17Probe
{
using Bank = std::array<BinProbModel_Std,3>;
struct Paths
{
  Bank parent, simple, priced, grouped;
};
inline thread_local std::map<unsigned,Paths> paths;
inline void start(int) { paths.clear(); }
inline void finish(CoeffCodingContext &,const TCoeff *,CompID) {}

inline bool same(const BinProbModel_Std &a, const BinProbModel_Std &b)
{
  return a.getState()==b.getState() && a.getStateUsed()==b.getStateUsed() &&
         a.getWinSizes()==b.getWinSizes() && a.getAdaptRateWeight()==b.getAdaptRateWeight() &&
         a.getAdaptRateOffset(false)==b.getAdaptRateOffset(false) &&
         a.getAdaptRateOffset(true)==b.getAdaptRateOffset(true);
}

inline void bin(CoeffCodingContext &ctx, const TCoeff *coeff, int scan, unsigned id,
                const BinProbModel_Std &entry, unsigned gt, unsigned par, TsR17::Prefix &prefix,
                const Ctx &after)
{
  int left,above;
  ctx.neighTS(left,above,scan,coeff);
  const unsigned n=unsigned(left!=0)+unsigned(above!=0);
  const unsigned base=id-n;
  const auto &live=static_cast<const CtxStore<BinProbModel_Std>&>(after);
  Bank native{live[base],live[base+1],live[base+2]};
  native[n]=entry;
  auto [it,fresh]=paths.emplace(base,Paths{native,native,native,native});
  auto &p=it->second;
  bool reset=false;
  for (unsigned i=0;i<3;++i) { reset |= !same(p.parent[i],native[i]); }
  if (reset) { p={native,native,native,native}; }

  const auto d=prefix.at(ctx,coeff,scan);
  const unsigned e=d.map(gt);
  const unsigned priceBit=gt^unsigned(d.priceFlip(p.priced[n].getFracBitsArray()));
  const unsigned slot=n==1 && d.predictor!=TsR17::small ? 2 : n;
  std::printf("@R17G %d %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
              scan,id,n,unsigned(d.predictor),gt,par,e,priceBit,slot,unsigned(fresh),unsigned(reset),
              p.parent[n].estFracBits(gt),p.simple[n].estFracBits(e),p.priced[n].estFracBits(priceBit),
              p.grouped[slot].estFracBits(e));
  p.parent[n].update(gt);
  p.simple[n].update(e);
  p.priced[n].update(priceBit);
  p.grouped[slot].update(e);
  CHECK(!same(p.parent[n],live[id]),"incorrect native gt1 context transition");
  prefix.accept(d,gt,par);
}
}
