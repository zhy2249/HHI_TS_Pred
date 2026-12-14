#pragma once

#include "TsBracketOdds.h"

namespace TsBorderOdds
{
// Each side is absent (0) or 1 + nearSilent + 2 * farSilent. Silence
// means all three packed amplitude peaks are zero. The two centres and
// slopes are fixed by CheckJointBorder, with no picture-local fitting.
constexpr int shift(unsigned left, unsigned top, unsigned skip)
{
  const unsigned sides = (left != 0) + (top != 0);
  const unsigned l = left ? left - 1 : 0;
  const unsigned t = top ? top - 1 : 0;
  const unsigned quiet = (l & 1) + (t & 1);
  if (skip > quiet || skip >= sides) return 0;
  const unsigned trials = sides - skip;
  const unsigned far = (l >> 1) + (t >> 1);
  const int agree = (left && (l == 0 || l == 3)) + (top && (t == 0 || t == 3));

  // One non-skip trial without/with a skipped side, then two trials.
  constexpr int center[3][3] = { { 60, 51, 0 }, { 63, 123, 115 }, { 125, 104, 100 } };
  const int x = 64 * int(quiet - skip) - (trials == 1 ? 18 : 22);
  const int z = 64 * agree - center[trials == 2 ? 2 : skip][far];
  return 9510 * x + 22809 * z;
}

constexpr auto makeTable()
{
  std::array<int, 50> result{};
  for (unsigned k = 0; k < 2; ++k)
    for (unsigned l = 0; l < 5; ++l)
      for (unsigned t = 0; t < 5; ++t)
        result[25 * k + 5 * l + t] = shift(l, t, k);
  return result;
}
inline constexpr auto table = makeTable();
static_assert([] {
  for (int d : table)
    if (d < -(1 << 22) || d > (1 << 22)) return false;
  return true;
}());

template<class Rect>
inline unsigned index(const TsTemporal::History &h, const Rect &r, unsigned skip)
{
  const auto *p = h.level.data();
  const unsigned s = h.stride;
  const unsigned l = r.x ? 1 + !p[r.y * s + r.x - 1] + 2 * !p[(r.Y - 1) * s + r.x - 1] : 0;
  const unsigned t = r.y ? 1 + !p[(r.y - 1) * s + r.x] + 2 * !p[(r.y - 1) * s + r.X - 1] : 0;
  return 25 * skip + 5 * l + t;
}

inline unsigned project(unsigned row, int d)
{
  if (!d) return row;
  constexpr int twiceUnit = 1 << 23;
  return TsBracketOdds::project(row, { uint64_t(twiceUnit + d), uint64_t(twiceUnit - d) });
}

template<class Rect>
inline unsigned select(unsigned row, unsigned skip, const TsTemporal::History &h, const Rect &r)
{
  return skip >= 2 ? row : project(row, table[index(h, r, skip)]);
}
}
