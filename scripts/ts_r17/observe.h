// Private native readback. The replayed contexts are value copies, never assigned to the decoder.
#pragma once
#include "CommonLib/TsR17Prefix.h"
#include <map>

namespace R17Probe
{
struct Pair
{
  BinProbModel_Std parent,alternative;
};
inline thread_local std::map<unsigned,Pair> models;
inline thread_local int poc;

inline void start(int picture)
{
  poc=picture;
  models.clear();
}

inline void bin(CoeffCodingContext &ctx, const TCoeff *coeff, int scan, unsigned index, const BinProbModel_Std &entry,
                unsigned gt, unsigned parity, TsR17::Prefix &prefix)
{
  const auto d=prefix.at(ctx,coeff,scan);
  const unsigned mapped=d.map(gt);
  auto inserted=models.emplace(index,Pair{entry,entry});
  auto &pair=inserted.first->second;
  const auto &parent=pair.parent;
  // A probability reset outside initCtxModels must be visible to both hypotheses.
  const bool discontinuity=parent.getState()!=entry.getState() || parent.getStateUsed()!=entry.getStateUsed() ||
    parent.getWinSizes()!=entry.getWinSizes() || parent.getAdaptRateWeight()!=entry.getAdaptRateWeight() ||
    parent.getAdaptRateOffset(0)!=entry.getAdaptRateOffset(0) || parent.getAdaptRateOffset(1)!=entry.getAdaptRateOffset(1);
  if (discontinuity) { pair={entry,entry}; }
  const auto &alternative=pair.alternative;
  std::printf("@R17E %d %u %u %u %u %u %u %u %u %u %u %u %d %d\n", scan,index,d.slot,unsigned(d.predictor),
              gt,parity,mapped,entry.estFracBits(0),entry.estFracBits(1),
              alternative.estFracBits(0),alternative.estFracBits(1),unsigned(ctx.remRegBins),
              int(inserted.second),int(discontinuity));
  pair.parent.update(gt);
  pair.alternative.update(mapped);
  prefix.accept(d,gt,parity);
}

inline void finish(CoeffCodingContext &ctx, const TCoeff *coeff, CompID c)
{
  const unsigned size=ctx.width()*ctx.height();
  std::printf("@R17TU %d %d %u %u %u %u %d",poc,int(c),ctx.width(),ctx.height(),1u<<ctx.log2CGWidth(),
              1u<<ctx.log2CGHeight(),ctx.remRegBins);
  for (unsigned i=0;i<size;++i) { std::printf(" %u",ctx.blockPos(i)); }
  for (unsigned i=0;i<size;++i) { std::printf(" %d",int(coeff[i])); }
  std::printf("\n");
}
}
