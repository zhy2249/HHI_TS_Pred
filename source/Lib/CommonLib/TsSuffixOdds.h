#pragma once
// Signed off by CheckSuffixPool.lean on the two fixed RA development windows.
#include "TsBracketOdds.h"

namespace TsSuffixOdds
{
inline constexpr std::array<TsBracketOdds::Mass, 15> pools = {{
  { 19440, 5555 },
  { 24063, 7155 },
  { 24980, 9278 },
  { 96306, 41426 },
  { 96306, 41426 },
  { 96306, 41426 },
  { 134301, 101064 },
  { 134301, 101064 },
  { 134301, 101064 },
  { 134301, 101064 },
  { 74465, 72592 },
  { 74465, 72592 },
  { 143552, 149454 },
  { 143552, 149454 },
  { 143552, 149454 }
}};
constexpr bool valid()
{
  for (const auto &m : pools)
    if (!m.up || !m.down || m.up >= (UINT64_C(1) << 40) || m.down >= (UINT64_C(1) << 40))
      return false;
  return true;
}
static_assert(valid(), "suffix masses exceed the proved arithmetic range");
constexpr auto corrections()
{
  std::array<std::array<uint16_t, 512>, 15> table{};
  for (unsigned i = 0; i < pools.size(); ++i)
    for (unsigned j = 0; j < 512; ++j)
      table[i][j] = TsBracketOdds::project(j, pools[i]);
  return table;
}
inline constexpr auto rows = corrections();
}
