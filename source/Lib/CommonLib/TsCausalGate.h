#pragma once
#include "TsBracketOdds.h"

namespace TsCausalGate
{
// R91 fixed monotone fit, indexed by family and 3 minus the signed
// count of support hits at the left/top samples. Missing sides abstain.
inline constexpr std::array<TsBracketOdds::Mass, 15> models = {{
  { 85258, 65577 },
  { 85258, 65577 },
  { 107257, 106576 },
  { 131413, 159739 },
  { 131413, 159739 },
  { 432529, 346202 },
  { 22829, 21628 },
  { 179874, 200696 },
  { 5723, 11366 },
  { 37817, 76362 },
  { 125107, 121133 },
  { 125107, 121133 },
  { 158439, 171525 },
  { 158439, 171525 },
  { 126370, 196102 }
}};

constexpr auto corrections()
{
  std::array<std::array<uint16_t,512>,15> table{};
  for (unsigned k = 0; k < models.size(); ++k)
    for (unsigned j = 0; j < 512; ++j)
      table[k][j] = TsBracketOdds::project(j,models[k]);
  return table;
}
inline constexpr auto rows = corrections();

template<class Rect>
inline unsigned evidence(const TsTemporal::History &grid, const Rect &r, unsigned family)
{
  if (!r.size() || (!r.x && !r.y)) return 0;
  // The joint chroma level is stored in the Cb field only.
  const unsigned mask = family == 0 ? 63 : family == 1 ? 3 : 60;
  unsigned code = 3;
  if (r.x) code = (grid.level[r.y * grid.stride + r.x - 1] & mask) ? code-1 : code+1;
  if (r.y) code = (grid.level[(r.y - 1) * grid.stride + r.x] & mask) ? code-1 : code+1;
  return code;
}
}
