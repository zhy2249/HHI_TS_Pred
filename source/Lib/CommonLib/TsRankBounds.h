#pragma once
#include "TsBracketOdds.h"

namespace TsRankBounds
{
// R109 discordant masses, conditional on a nonzero neighbour. The
// corresponding R108/R109 observations and integer fit are checked in Lean.
inline constexpr TsBracketOdds::Mass low  = {100347, 129245};
inline constexpr TsBracketOdds::Mass high = {156624, 88198};
static_assert(low.up > 0 && low.up < low.down && low.down < (UINT64_C(1) << 40));
static_assert(high.down > 0 && high.down < high.up && high.up < (UINT64_C(1) << 40));

constexpr auto corrections()
{
  std::array<std::array<uint16_t, 512>, 2> table{};
  for (unsigned j = 0; j < 512; ++j)
  {
    table[0][j] = TsBracketOdds::project(j, low);
    table[1][j] = TsBracketOdds::project(j, high);
  }
  return table;
}
inline constexpr auto rows = corrections();

// Values encode bounds on the REAL level, not on its partial coded rank.
// 0 means <=1, 1 means unresolved and 2 means >=2.
constexpr uint8_t update(unsigned predictor, unsigned greater, unsigned parity)
{
  return !greater ? uint8_t(predictor) : uint8_t(parity || predictor == 0 ? 2 : 1);
}

struct Group
{
  std::array<uint8_t, 16> states{};
  unsigned slot = 0;
  unsigned prior = 0;

  template<class Context, class Level>
  unsigned select(const Context &c, const Level *coeff, int scan)
  {
    const unsigned lw = c.log2CGWidth(), lh = c.log2CGHeight();
    CHECK(lw + lh > 4, "Unsupported TS group area for R109");
    const unsigned width = 1u << lw;
    const unsigned x = c.posX(scan), y = c.posY(scan);
    const unsigned dx = x & (width - 1), dy = y & ((1u << lh) - 1);
    slot = dx + (dy << lw);
    const unsigned pos = c.blockPos(scan);
    const auto left = x ? coeff[pos - 1] : 0;
    const auto above = y ? coeff[pos - c.width()] : 0;
    // Interior levels have only their sign and first pass bins in the
    // reader. Exact comparisons are confined to preceding groups.
    const unsigned a = dx ? states[slot - 1] : (left < -1 || left > 1 ? 2u : 0u);
    const unsigned b = dy ? states[slot - width] : (above < -1 || above > 1 ? 2u : 0u);
    prior = std::max(a, b);
    if (prior == 2) return 2;
    return prior == 0 && (left != 0 || above != 0) ? 1u : 0u;
  }

  void store(unsigned greater, unsigned parity)
  {
    states[slot] = update(prior, greater, parity);
  }
};
}
