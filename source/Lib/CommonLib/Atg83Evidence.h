#pragma once
#include <cstdint>
#include <algorithm>
namespace Atg83
{
// Only observed syntax or prefixes whose magnitudes have already been decoded.
struct Evidence
{
  uint16_t left, above, lm, am, prediction, tool, xclass, yclass, dep, type;
  uint16_t r, rr, b, bb, diag, nst;
  uint16_t pieces[2], half[2], offset[2], cover[2], thin[2], flags[2], support[2], narrow[2];
  uint16_t axis, hx, hy, ax, ay, mx, my, rev, lastX, lastY;
  uint16_t bandL, bandA, fillL, fillA, peaks[2], mean[2], strong[2], highest[2];
  uint16_t dc, top[5], px[5], py[5], total, count, gt, tr;
};
static_assert(sizeof(Evidence)==148);
inline unsigned bits(unsigned x)
{
#if defined(__GNUC__) || defined(__clang__)
  return x ? 32-__builtin_clz(x) : 0;
#else
  unsigned w=0;
  while (x) { x>>=1; ++w; }
  return w;
#endif
}
} // namespace Atg83
