#pragma once
#include <algorithm>
#include <cstdint>
namespace TsSignStorage
{
inline constexpr uint8_t pack(bool value,unsigned cls){return uint8_t((cls<<2)+unsigned(value));}
inline constexpr unsigned classOf(uint8_t word){return word>>2;}
inline constexpr unsigned bit(uint8_t word)
{
#if (JVET_BJUT_TS_R73_LAYOUT & 2)
  return word&1;
#else
  return word;
#endif
}
inline constexpr unsigned live(unsigned area,uint32_t count)
{
  return std::min(area,unsigned(count&65535u));
}
}
