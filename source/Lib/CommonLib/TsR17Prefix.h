#pragma once

#include <algorithm>
#include <array>
#include <cstdint>

namespace TsR17
{
// Bounds on the true magnitude given only the first-pass rank prefix.
// The maximum of two classes bounds the maximum of the two magnitudes.
enum Bound : uint8_t { small = 0, unknown = 1, large = 2 };

struct Decision
{
  unsigned slot;
  Bound predictor;

  unsigned map(unsigned bit) const { return bit ^ unsigned(predictor == large); }

  // Price ties and ambiguous classes keep the original bin assignment.
  template<class Prices>
  bool priceFlip(const Prices &p) const
  {
    return (predictor == large && p.intBits[1] > p.intBits[0]) ||
           (predictor == small && p.intBits[0] > p.intBits[1]);
  }
};

class Prefix
{
  // One rectangular coefficient group. A zero or absent neighbour is small.
  std::array<Bound,16> m_bounds{};

  template<class T>
  static Bound exact(T value) { return value < -1 || value > 1 ? large : small; }

public:
  template<class Context, class T>
  Decision at(const Context &ctx, const T *coeff, int scan) const
  {
    const unsigned width = ctx.width();
    const unsigned pos = ctx.blockPos(scan);
    const unsigned x = pos % width;
    const unsigned y = pos / width;
    const unsigned groupWidth = 1u << ctx.log2CGWidth();
    const unsigned groupHeight = 1u << ctx.log2CGHeight();
    const unsigned column = x % groupWidth;
    const unsigned row = y % groupHeight;
    const unsigned slot = row * groupWidth + column;
    // Only an earlier, fully inverted group supplies raw magnitudes.
    const Bound left = column ? m_bounds[slot-1] : (x ? exact(coeff[pos-1]) : small);
    const Bound above = row ? m_bounds[slot-groupWidth] : (y ? exact(coeff[pos-width]) : small);
    return {slot, std::max(left,above)};
  }

  void accept(Decision d, unsigned gt1, unsigned parity)
  {
    if (!gt1) { m_bounds[d.slot] = d.predictor; }
    else { m_bounds[d.slot] = parity || d.predictor == small ? large : unknown; }
  }
};
}
