#pragma once
#include "TsSignMarginTable.h"
#if JVET_BJUT_TS_R72
#include "TsRelativeSign.h"
#endif
#include <array>
#include <cstdlib>
namespace TsSignMarginFast
{
inline bool checking()
{
  static const bool on=[](){const char *s=std::getenv("TS_R56_CHECK");return s && s[0]=='1' && !s[1];}();
  return on;
}
struct Shape
{
  std::array<bool,4> pair{};
  bool uniform=true,anyPair=false;
};
constexpr auto makeShapes()
{
  std::array<std::array<Shape,3>,8> shapes{};
  for(unsigned f=0;f<8;++f)for(unsigned r=0;r<3;++r){
    auto &s=shapes[f][r];const auto &row=TsSignMargin::offsets[f][r];
    for(unsigned i=0;i<16;++i){
      if(row[i]!=row[i%4]){s.pair[i%4]=true;s.anyPair=true;}
      if(row[i]!=row[0])s.uniform=false;
    }
  }
  return shapes;
}
inline constexpr auto shapes=makeShapes();
constexpr auto makeSlots()
{
  std::array<uint16_t,511> slots{};unsigned next=1;
  for(const auto &f:TsSignMargin::offsets)for(const auto &r:f)for(int h:r)
    if(!slots[h+255])slots[h+255]=next++;
#if JVET_BJUT_TS_R72
  for(const auto &f:TsRelativeSign::offsets)for(const auto &r:f)for(int h:r)
    if(!slots[h+255])slots[h+255]=next++;
#endif
  return slots;
}
inline constexpr auto slots=makeSlots();
constexpr unsigned countSlots()
{
  unsigned n=0;for(unsigned v:slots)if(v>n)n=v;return n+1;
}
constexpr auto makeStates()
{
  std::array<std::array<uint16_t,512>,countSlots()> all{};
  for(int h=-255;h<=255;++h){
    unsigned slot=slots[h+255];if(!slot)continue;
    for(unsigned j=0;j<512;++j){
      unsigned p=2*j+1,n=p*(256+h),den=n+(1024-p)*(256-h);
      unsigned q=unsigned((uint64_t(32768)*n+den/2)/den);
      all[slot][j]=uint16_t(q<1?1:q>32767?32767:q);
    }
  }
  return all;
}
inline constexpr auto states=makeStates();
}
