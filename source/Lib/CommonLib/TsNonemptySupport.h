// Native probability-grid projection of the TS first-hit distribution, R23.
#pragma once
#include "Contexts.h"
#include <array>
#include <algorithm>

namespace TsNonemptySupport
{
constexpr unsigned scale = 32768;
constexpr int maxSites = 64;  // LBeu TS <= 32x32; a regular group contains <= 16 positions.

struct Distribution : ProbModelTables
{
  int size = 0;
  unsigned base = 0;
  std::array<uint8_t,maxSites> slot;
  std::array<uint16_t,maxSites> nativeState, adjustedState;

  static unsigned unit(unsigned state) { return (state & ~63u) + 32; }
  static unsigned price(unsigned state, bool b) { return m_binFracBits[state >> 6].intBits[b]; }

  template<class Slot>
  void prepare(int count,unsigned firstContext,int contextCount,const Ctx &ctx,Slot which)
  {
    size=count>=2 && count<=maxSites ? count : 0;
    if(!size) { return; }
    base=firstContext;
    const auto &live=static_cast<const CtxStore<BinProbModel_Std> &>(ctx);
    std::array<BinProbModel_Std,3> zeros;
    for(int i=0;i<contextCount;++i) { zeros[i]=live[base+i]; }
    for(int i=0;i<size;++i)
    {
      slot[i]=which(i);
      CHECK(slot[i]>=contextCount,"Invalid all-zero significance context");
      auto &model=zeros[slot[i]];
      nativeState[i]=model.state();
      model.update(0);
    }
    adjustedState[size-1]=nativeState[size-1]; // The end indicator is inferred.
    unsigned excluded=scale-unit(nativeState[size-1]);
    for(int i=size-2;i>=0;--i)
    {
      const unsigned p=unit(nativeState[i]);
      excluded=((scale-p)*excluded)/scale;
      const unsigned allowed=scale-excluded;
      const unsigned corrected=std::min(scale-1,(p*scale+allowed/2)/allowed);
      adjustedState[i]=(corrected>>6)==(nativeState[i]>>6) ? nativeState[i] : corrected;
    }
  }
};

inline unsigned contextBase(bool switched,bool groups)
{
  if(groups) { return (switched?Ctx::TsSigCoeffGroupCtxSetSwitch:Ctx::TsSigCoeffGroup)(0); }
  return (switched?Ctx::TsSigFlagCtxSetSwitch:Ctx::TsSigFlag)(0);
}

template<class Geometry> void coefficientPath(Distribution &path,const Geometry &g,
                         const TCoeff *q,bool switched,const Ctx &ctx,int budget)
{
  const int first=g.minSubPos(),n=g.maxSubPos()-first+1;
  if(budget<n+3) { path.size=0; return; }
  const int x0=g.posX(first),y0=g.posY(first);
  path.prepare(n,contextBase(switched,false),3,ctx,[&](int i)
  {
    const int s=first+i,x=g.posX(s),y=g.posY(s),pos=g.blockPos(s);
    // The zero-prefix model can consult previously decoded neighbour groups.
    return int(x==x0 && x>0 && q[pos-1]!=0)+int(y==y0 && y>0 && q[pos-int(g.width())]!=0);
  });
}
} // namespace TsNonemptySupport
