#pragma once
// Equal isotonic blocks share one lookup table. Only the 63 class indices
// depend on the distance to the inferred last group.
#include "TsBracketOdds.h"
namespace TsGroupOdds
{
inline constexpr std::array<TsBracketOdds::Mass, 10> masses = {{
  { 64438, 23157 },
  { 33265, 13234 },
  { 26060, 19477 },
  { 16227, 12303 },
  { 23022, 22710 },
  { 21799, 30779 },
  { 3384, 5093 },
  { 20130, 32594 },
  { 512, 917 },
  { 512, 943 }
}};
inline constexpr std::array<uint8_t, 63> pool = {
  0, 1, 2, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5,
  5, 5, 5, 5, 5, 5, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7,
  7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
  7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 9
};
constexpr bool valid()
{
  for (const auto &m : masses)
    if (!m.up || !m.down || m.up >= (UINT64_C(1) << 40) || m.down >= (UINT64_C(1) << 40))
      return false;
  for (auto i : pool)
    if (i >= masses.size())
      return false;
  return true;
}
static_assert(valid(), "invalid TS group table");
constexpr auto corrections()
{
  std::array<std::array<uint16_t, 512>, masses.size()> table{};
  for (unsigned i = 0; i < masses.size(); ++i)
    for (unsigned j = 0; j < 512; ++j)
      table[i][j] = TsBracketOdds::project(j, masses[i]);
  return table;
}
inline constexpr auto rows = corrections();
}
