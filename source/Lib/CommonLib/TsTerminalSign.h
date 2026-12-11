#pragma once
#include <cstdint>
#include <array>
#include <cstdlib>
#include <utility>
#include <vector>

namespace TsTerminalSign
{
constexpr int64_t oneBit=32768;
inline unsigned signBit(int mode,unsigned state){return (state>>(mode==2?1:0))&1u;}
struct Result
{
  int state=-1;
  int64_t price=0;
  bool hidden=false;
};
template<class Terminal> Result choose(int mode,int count,bool negative,const Terminal *states)
{
  Result best;
  for(int s=0;s<count;++s)
  {
    const auto &p=states[s];
    if(p.rdCost>=oneBit || p.prevId < -1)continue;
    const bool hide=p.absLevel>0 && p.prevId>=0;
    if(hide && signBit(mode,s)!=unsigned(negative))continue;
    const int64_t cost=p.rdCost-(hide?oneBit:0);
    if(cost<best.price)best={s,cost,hide};
  }
  return best;
}
inline bool observing()
{
  static const bool on=[](){const char *v=std::getenv("TS_R52_AUDIT");return v && v[0]=='1' && !v[1];}();
  return on;
}
struct Trial
{
  bool valid=false;
  int8_t mode=0,anchor=-1,test=-1;
  uint8_t sourceNegative=0,anchorHidden=0,testHidden=0;
  int64_t anchorCost=0,testCost=0;
  int32_t anchorDC=0,testDC=0,last=-1;
  uint64_t signature=14695981039346656037ULL;
  std::vector<std::pair<int,int>> edits;
#if JVET_BJUT_TS_R53_AUDIT
  static constexpr int32_t clip=12*oneBit;
  std::array<int32_t,8> relative{};
  int32_t silence=clip;
  uint8_t maskAll=0,maskBypass=0;
#endif
};
inline uint64_t mix(uint64_t h,int32_t q)
{
  return (h^uint32_t(q))*1099511628211ULL;
}
}
