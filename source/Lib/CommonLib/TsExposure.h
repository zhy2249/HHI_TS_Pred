#pragma once

#include "TsBracketOdds.h"
#include "TsTemporalOnline.h"

namespace TsExposure
{
// The constants and slopes are certified by CheckConditionalSupport and
// CheckExposureShift. PB slots group Y by earlier chroma presence, then
// Cb, Cr given Cb=0 and Cr given Cb=1. Inter Y with both chroma flags zero
// is inferred at depth zero. I slices have their own four slots.
inline constexpr std::array<TsBracketOdds::Mass, 10> level = {{
  {235902, 258743}, {49590, 23112}, {211094, 154763}, {140129, 93282}, {56395, 63871},
  {5632, 5632},     {16310, 11010}, {82774, 112749},  {42982, 76485},  {26934, 24214}
}};
inline constexpr std::array<int, 14> slope = {{
  11387, 24892, 25356, 15215, 0, 0, 0, 0, 0, 0, 12236, 9802, 10242, 7788
}};

constexpr auto levelRows()
{
  std::array<std::array<uint16_t, 512>, 10> result{};
  for (unsigned i = 0; i < level.size(); ++i)
    for (unsigned j = 0; j < 512; ++j)
      result[i][j] = TsBracketOdds::project(j, level[i]);
  return result;
}
inline constexpr auto rows = levelRows();

struct Unit
{
  unsigned limit = 0;
  unsigned offset = 0;
  unsigned seen = 0;

  unsigned slot(unsigned c) const
  {
    if (offset == 10)
      return 10 + c + (c == 2 ? seen : 0);
    return offset + (c == 0 ? seen : c == 1 ? 2 : 3 + seen);
  }
};

inline unsigned shifted(TsTemporal::History::Exposure &s, unsigned j, unsigned x, int k)
{
  if (!k) return j;
  const unsigned v = (2 * j + 1) * (1023 - 2 * j);
  if (s.weight >= (UINT64_C(1) << 49))
    s.weight = s.moment = 0;
  s.weight += v;
  s.moment += x * v;
  // The current size and base probability are known before the current
  // bin. Only the level evidence has to wait until the bin is decoded.
  const int center = int((s.moment + s.weight / 2) / s.weight);
  const int64_t d = int64_t(k) * (int(x) - center);
  if (!d) return j;
  constexpr uint64_t unit = UINT64_C(1) << 22;
  return TsBracketOdds::project(j, {unit + (d > 0 ? uint64_t(d) : 0),
                                    unit + (d < 0 ? uint64_t(-d) : 0)});
}
} // namespace TsExposure
