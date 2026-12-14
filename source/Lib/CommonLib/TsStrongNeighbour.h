#pragma once
#include "TsStrongDelta.h"

namespace TsStrongNeighbour
{
// Refine the two support votes already used by R92. Joint CbCr can
// write the chroma coefficient peak in the Cb field alone.
constexpr unsigned slot(unsigned c, unsigned left, unsigned top)
{
  const unsigned support = c ? 60 : 3;
  const unsigned strong = c ? 40 : 2;
  const unsigned k = unsigned((left & support) != 0) + unsigned((top & support) != 0);
  const unsigned h = unsigned((left & strong) != 0) + unsigned((top & strong) != 0);
  return k == 0 ? 0 : k == 1 ? 1 + h : 3 + h;
}

constexpr unsigned select(unsigned g, unsigned s, unsigned j)
{
  return unsigned(int(j) + TsStrongDelta::offset[TsStrongDelta::route[g][s]][j]);
}

template<class PictureHistory, class Rect>
inline unsigned adjust(const PictureHistory &pic, const Rect &r, unsigned c, unsigned g, unsigned base)
{
  if (!r.size() || !r.x || !r.y) return base;
  const auto left = pic.level[r.y * pic.stride + r.x - 1];
  const auto top  = pic.level[(r.y - 1) * pic.stride + r.x];
  return select(g, slot(c, left, top), base);
}
} // namespace TsStrongNeighbour
