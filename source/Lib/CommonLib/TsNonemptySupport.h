// Native probability-grid projection of the TS first-hit distribution, R23.
#pragma once
#include "Contexts.h"
#include <array>
#include <algorithm>

namespace TsNonemptySupport
{
constexpr unsigned scale = 32768;
constexpr int maxSites = 64;  // LBeu TS <= 32x32; a regular group contains <= 16 positions.

enum class Strength { Full, OddsCenter };

constexpr unsigned center(unsigned alpha)
{
  const unsigned product=scale*alpha;
  unsigned root=0;
  for(unsigned bit=1u<<14;bit;bit>>=1)
  {
    const unsigned q=root|bit;
    if(q*q<=product) { root=q; }
  }
  return root+(root*(root+1)<product);
}

constexpr std::array<unsigned,512> centerTable()
{
  std::array<unsigned,512> table{};
  for(unsigned i=0;i<table.size();++i) { table[i]=center(i*64+32); }
  return table;
}
inline constexpr auto oddsCenters=centerTable();

struct Distribution : ProbModelTables
{
  int size = 0;
  unsigned base = 0;
  unsigned terminal = 0;
  std::array<uint8_t,maxSites> slot;
  std::array<uint16_t,maxSites> nativeState, adjustedState;

  static unsigned unit(unsigned state) { return (state & ~63u) + 32; }
  static unsigned price(unsigned state, bool b) { return m_binFracBits[state >> 6].intBits[b]; }

  template<class Slot>
  void prepare(int count,unsigned firstContext,int contextCount,const Ctx &ctx,Slot which,Strength strength=Strength::Full)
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
    terminal=strength==Strength::OddsCenter ? oddsCenters[nativeState[size-1]>>6] : unit(nativeState[size-1]);
    unsigned excluded=scale-terminal;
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
                         const TCoeff *q,bool switched,const Ctx &ctx,int budget,Strength strength=Strength::Full)
{
  const int first=g.minSubPos(),n=g.maxSubPos()-first+1;
  if(budget<n+3) { path.size=0; return; }
  const int x0=g.posX(first),y0=g.posY(first);
  path.prepare(n,contextBase(switched,false),3,ctx,[&](int i)
  {
    const int s=first+i,x=g.posX(s),y=g.posY(s),pos=g.blockPos(s);
    // The zero-prefix model can consult previously decoded neighbour groups.
    return int(x==x0 && x>0 && q[pos-1]!=0)+int(y==y0 && y>0 && q[pos-int(g.width())]!=0);
  },strength);
}
// Used only by the true entropy writer/reader; RDOQ and transform/mode estimators keep their native prices.
struct TuState
{
  bool switched=false;
  unsigned mask=0;
  Distribution groups;
  void start(unsigned enable,bool alt,int n,const Ctx &ctx)
  {
    mask=enable;switched=alt;
    if(mask&1) { groups.prepare(n,contextBase(switched,true),1,ctx,[](int){return 0;},Strength::OddsCenter); }
  }
};

template<class Operation> inline unsigned code(Distribution *path,int i,unsigned id,Ctx &ctx,Operation operation)
{
  if(!path || !path->size) { return operation(); }
  const auto oldState=path->nativeState[i], newState=path->adjustedState[i];
  unsigned bit;
  if(oldState==newState) { bit=operation(); }
  else
  {
    auto &model=static_cast<CtxStore<BinProbModel_Std>&>(ctx)[id];
    CHECK(path->base+path->slot[i]!=id || model.state()!=oldState,"R24 all-zero path lost synchrony");
    const uint8_t weight=model.getAdaptRateWeight();
    model.setAdaptRateWeight(18); // table weights (16,16), sum 32
    model.setStateUsed({newState,newState});
    bit=operation();
    // Native update() rebuilds both effective states from the two stored states
    // and the decoded bit. Neither input was overwritten. Only the weight remains synthetic.
    model.setAdaptRateWeight(weight);
  }
  if(bit) { path->size=0; }
  return bit;
}
template<class Encoder> inline void write(Encoder &codec,Distribution *p,int i,unsigned id,unsigned bit)
{
  code(p,i,id,codec.getCtx(),[&]{codec.encodeBin(bit,id);return bit;});
}
template<class Decoder> inline unsigned read(Decoder &codec,Distribution *p,int i,unsigned id)
{
  return code(p,i,id,codec.getCtx(),[&]{return codec.decodeBin(id);});
}

} // namespace TsNonemptySupport
