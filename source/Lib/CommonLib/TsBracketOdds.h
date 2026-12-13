#pragma once
#include "TsTwoReference.h"
#include "TsBracketMass.h"

namespace TsBracketOdds
{
using TsTemporal::History;

// Exact projection of the discordant-event odds onto CABAC's 512 midpoints.
// Ties go to the upper row. Positive 40-bit masses keep every product below 2^64.
constexpr uint16_t project(unsigned row, Mass m)
{
  const uint64_t yes = m.up * (2 * row + 1);
  const uint64_t no  = m.down * (1023 - 2 * row);
  return uint16_t(512 * yes / (yes + no));
}

constexpr auto corrections()
{
  std::array<std::array<uint16_t, 512>, 7> table{};
  for (unsigned i = 0; i < table.size(); ++i)
    for (unsigned j = 0; j < table[i].size(); ++j)
      table[i][j] = project(j, masses[i]);
  return table;
}
inline constexpr auto rows = corrections();

template<class Rect>
inline bool present(const History &h, const Rect &r)
{
  if (!h.wordStride)
    return TsTwoReference::area(h, r) != 0;
  uint64_t hits = 0;
  TsSupportWords::visit(h.wordStride, r.x, r.y, r.X, r.Y,
                        [&](unsigned i, uint64_t mask) { hits |= h.occupied[i] & mask; });
  return hits != 0;
}

struct Bracket
{
  const History *left = nullptr;
  const History *right = nullptr;

  void consider(const History &h, int poc)
  {
    if (h.poc < poc && (!left || h.poc > left->poc))
      left = &h;
    if (h.poc > poc && (!right || h.poc < right->poc))
      right = &h;
  }

  void finish(int poc)
  {
    if (!left || !right || int64_t(left->poc) + right->poc != 2 * int64_t(poc))
      right = nullptr;
  }

  template<class Rect>
  unsigned select(unsigned base, unsigned band, const Rect &r) const
  {
    if (!right)
      return base;
    // R82 already used the nearer past grid exactly when the spacing is 1.
    const unsigned b = present(*right, r);
    const unsigned i = band < 5 ? 2 * unsigned(band != 0) + b : 4 + unsigned(present(*left, r)) + b;
    return rows[i][base];
  }
};
}
