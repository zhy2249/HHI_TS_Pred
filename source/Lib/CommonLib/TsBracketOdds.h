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

#if JVET_BJUT_TS_R86
// Symmetric, monotone discordant-odds fit on the R85 development streams.
inline constexpr Mass edgeMass{ 670308, 473672 };
constexpr auto edgeCorrections()
{
  std::array<std::array<uint16_t, 512>, 2> table{};
  for (unsigned j = 0; j < table[0].size(); ++j)
  {
    table[0][j] = project(j, { edgeMass.down, edgeMass.up });
    table[1][j] = project(j, edgeMass);
  }
  return table;
}
inline constexpr auto edgeRows = edgeCorrections();

// The native context already includes left/top skip at the near ends.
// Inspect only the far ends of the same borders on the causal level grid.
template<class Rect>
inline unsigned edge(unsigned base, unsigned context, const History &current, const Rect &r)
{
  const unsigned left = r.x && !current.level[(r.Y - 1) * current.stride + r.x - 1];
  const unsigned top  = r.y && !current.level[(r.y - 1) * current.stride + r.X - 1];
  const unsigned votes = left + top;
  return votes == context ? base : edgeRows[votes > context][base];
}
#endif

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
  unsigned group(unsigned band, const Rect &r) const
  {
    if (!right)
      return 7;
    // R82 already used the nearer past grid exactly when the spacing is 1.
    const unsigned b = present(*right, r);
    return band < 5 ? 2 * unsigned(band != 0) + b : 4 + unsigned(present(*left, r)) + b;
  }

  template<class Rect>
  unsigned select(unsigned base, unsigned band, const Rect &r) const
  {
    const unsigned i = group(band,r);
    return i == 7 ? base : rows[i][base];
  }
};
}
