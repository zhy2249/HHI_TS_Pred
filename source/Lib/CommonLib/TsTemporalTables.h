#pragma once
#include <array>
#include <cstdint>
namespace TsTemporal
{
// Frozen on the four registered development windows.
inline constexpr int coefficientShift[18][3]={
  {-3, 25, 31},
  {-1, -1, 6},
  {0, 0, 0},
  {-8, -1, 27},
  {0, 0, 0},
  {0, 0, 0},
  {-15, 0, 57},
  {-12, 0, 9},
  {-28, -5, 11},
  {-33, -18, -3},
  {-21, -21, -21},
  {-15, -15, -15},
  {0, 0, 0},
  {0, 0, 0},
  {-31, -31, -31},
  {0, 0, 0},
  {0, 0, 0},
  {0, 0, 0}
};
inline constexpr int gateShift[5][5]={
  {58, -30, -45, -56, -56},
  {-54, 0, 0, 0, 43},
  {0, 0, 0, 0, 0},
  {-12, 114, 114, 114, 114},
  {-15, -15, -15, -15, -15}
};
constexpr bool sharesCoefficientClass(unsigned first,unsigned end)
{
  for(unsigned f=first;f<end;++f)
    if(coefficientShift[f][0]!=coefficientShift[f][1] || coefficientShift[f][1]!=coefficientShift[f][2])return false;
  return true;
}
inline constexpr std::array<bool,3> sharedClass={sharesCoefficientClass(0,6),sharesCoefficientClass(6,12),sharesCoefficientClass(12,18)};
constexpr auto unusedGates()
{
  std::array<bool,5> allZero{};
  for(unsigned f=0;f<5;++f){
    allZero[f]=true;
    for(int h:gateShift[f])if(h)allZero[f]=false;
  }
  return allZero;
}
inline constexpr auto unusedGate=unusedGates();
constexpr auto makeSlots()
{
  std::array<uint8_t,511> table{};
  unsigned next=1;
  for(const auto &family:coefficientShift)for(int h:family)if(h && !table[h+255])table[h+255]=next++;
  for(const auto &family:gateShift)for(int h:family)if(h && !table[h+255])table[h+255]=next++;
  return table;
}
inline constexpr auto slots=makeSlots();
constexpr unsigned countSlots()
{
  unsigned m=0;for(auto x:slots)if(x>m)m=x;return m+1;
}
constexpr auto makeRows()
{
  std::array<std::array<uint16_t,512>,countSlots()> rows{};
  for(int h=-255;h<=255;++h){
    const auto slot=slots[h+255];if(!slot)continue;
    for(unsigned i=0;i<512;++i){
      const unsigned p=2*i+1,num=p*(256+h),den=num+(1024-p)*(256-h);
      const unsigned q=unsigned((uint64_t(32768)*num+den/2)/den);
      rows[slot][i]=uint16_t((q<1?1:q>32767?32767:q)>>6);
    }
  }
  return rows;
}
inline constexpr auto rows=makeRows();
}
