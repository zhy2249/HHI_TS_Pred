#pragma once
#include <array>
#include <algorithm>
#include <cstdint>

namespace TsDQHazard
{
constexpr uint64_t Q=32768;
constexpr uint64_t f(uint64_t r){return r*r*r*(Q+r);}
struct Point {uint16_t root,even,odd;};
constexpr Point model(unsigned index)
{
  const uint64_t target=2*(64*index+32)*Q*Q*Q;
  unsigned lo=0,hi=unsigned(Q);
  for(int i=0;i<16;++i){const unsigned m=(lo+hi+1)/2;if(f(m)<=target)lo=m;else hi=m-1;}
  const uint64_t r=lo+(lo<Q && f(lo+1)-target<target-f(lo));
  const uint64_t cube=r*r*r,den=Q*Q*Q;
  return {uint16_t(r),uint16_t(std::clamp((cube*r+den/2)/den,uint64_t(1),Q-1)),
          uint16_t(std::clamp((cube+Q*Q/2)/(Q*Q),uint64_t(1),Q-1))};
}
constexpr std::array<Point,512> table()
{
  std::array<Point,512> out{};for(unsigned i=0;i<out.size();++i)out[i]=model(i);return out;
}
inline constexpr auto grid=table();
inline unsigned estimate(unsigned raw,unsigned e)
{
  const auto &v=grid[raw>>6];const unsigned result=e?v.odd:v.even;
  return (result>>6)==(raw>>6)?raw:result;
}
}
