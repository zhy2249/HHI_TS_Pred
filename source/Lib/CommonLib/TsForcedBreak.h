#pragma once
#include "TsBorderOdds.h"

namespace TsForcedBreak
{
// The same side codes as R136. Count only changes forced by the
// native skip count and two visible far ends. Missing borders bypass.
constexpr unsigned count(unsigned left, unsigned top, unsigned skip)
{
  if (!left || !top || !skip) return 0;
  const unsigned l = left - 1, t = top - 1;
  const unsigned nearSilent = (l & 1) + (t & 1);
  const unsigned farSilent = (l >> 1) + (t >> 1);
  return nearSilent >= skip && farSilent < skip ? skip - farSilent : 0;
}

constexpr auto makeCounts()
{
  std::array<uint8_t, 75> v{};
  for (unsigned k = 0; k < 3; ++k)
    for (unsigned l = 0; l < 5; ++l)
      for (unsigned t = 0; t < 5; ++t)
        v[25 * k + 5 * l + t] = uint8_t(count(l, t, k));
  return v;
}

inline constexpr auto counts = makeCounts();

// Closed lower endpoints of the odds intervals preserving all 512
// rows. CheckBorderCompression certifies equality to the large ratios.
constexpr auto makeRows()
{
  std::array<std::array<uint16_t, 512>, 2> v{};
  for (unsigned j = 0; j < 512; ++j)
  {
    v[0][j] = TsBracketOdds::project(j, { 103545, 156281 });
    v[1][j] = TsBracketOdds::project(j, { 30739, 99091 });
  }
  return v;
}

inline constexpr auto rows = makeRows();

inline unsigned alternative(unsigned row, unsigned index)
{
  const unsigned m = counts[index];
  return m ? rows[m - 1][row] : row;
}
}
