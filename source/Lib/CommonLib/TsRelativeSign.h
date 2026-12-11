#pragma once
#include "CommonDef.h"
#include <algorithm>
#include <array>
#include <cstdint>
namespace TsRelativeSign
{
// Pre-registered R48 four-window relative confidence estimator.
inline constexpr int16_t offsets[8][3][16]={
  {
    {15, -13, -31, -31, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63},
    {15, -13, -31, -31, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63},
    {15, -13, -31, -31, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63}
  },
  {
    {31, 0, -15, -46, -62, -62, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63},
    {31, 0, -15, -46, -62, -62, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63},
    {31, 0, -15, -46, -62, -62, -63, -63, -63, -63, -63, -63, -63, -63, -63, -63}
  },
  {
    {10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
  },
  {
    {19, 7, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {19, 7, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {19, 7, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
  },
  {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
  },
  {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
  },
  {
    {31, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {31, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {31, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
  },
  {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
  }
};
struct Breaks {std::array<uint8_t,15> threshold{};unsigned count=0;};
constexpr auto transitions()
{
  std::array<std::array<Breaks,3>,8> result{};
  for(unsigned f=0;f<8;++f)for(unsigned k=0;k<3;++k){
    auto &b=result[f][k];
    for(unsigned j=1;j<16;++j)if(offsets[f][k][j]!=offsets[f][k][j-1])b.threshold[b.count++]=uint8_t(j);
  }
  return result;
}
inline constexpr auto breaks=transitions();
inline unsigned representative(unsigned low,unsigned high,const Breaks &b)
{
  const uint64_t numerator=16ULL*(high-low),denominator=uint64_t(high)+low+2;
  unsigned cls=0;
  for(unsigned i=0;i<b.count;++i){
    const unsigned next=b.threshold[i];
    if(numerator<next*denominator)break;
    cls=next;
  }
  return cls;
}
template<class Costs> inline unsigned classify(const Costs &cost,unsigned start,unsigned length,unsigned f,unsigned rank,
                                                  unsigned best,bool checking)
{
  const auto &b=breaks[f][rank];if(!b.count)return 0;
  const unsigned half=length/2;
  const unsigned other=start+((best&half)?0:half);
  const auto first=cost.begin()+other;
  const unsigned low=cost[best]>>SIGN_PRED_MAX_NUM;
  const unsigned high=(*std::min_element(first,first+half))>>SIGN_PRED_MAX_NUM;
  const unsigned id=representative(low,high,b);
  if(checking){
    const auto begin=cost.begin()+start,middle=begin+half,end=middle+half;
    unsigned left=*std::min_element(begin,middle),right=*std::min_element(middle,end);
    CHECK(cost[best]!=std::min(left,right),"retained prefix winner changed");
    left>>=SIGN_PRED_MAX_NUM;right>>=SIGN_PRED_MAX_NUM;
    const unsigned full=unsigned(16ULL*(std::max(left,right)-std::min(left,right))/(uint64_t(left)+right+2));
    CHECK(offsets[f][rank][id]!=offsets[f][rank][full],"threshold classification changed the sign price");
  }
  return id;
}
}
