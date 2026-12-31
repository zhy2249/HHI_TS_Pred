#include "CommonDef.h"
#if JVET_BJUT_ATG_E81
#include "AtgPath.h"
#include "AtgE4.h"
#include <array>

namespace AtgPath
{
namespace
{
constexpr unsigned familyOf(unsigned c)
{
  if (c < 10) return 0;
  if (c < 25) return 1;
  if (c < 28) return 2;
  if (c < 31) return 3;
  if (c < 41) return 4;
  if (c < 70) return 5;
  if (c < 107) return 6;
  if (c >= 109 && c < 167) return 7;
  if (c == 167) return 8;
  if ((c >= 168 && c < 175) || (c >= 1296 && c < 1299)) return 9;
  if ((c >= 711 && c < 833) || (c >= 1125 && c < 1203)) return 10;
  if ((c >= 175 && c < 179) || (c >= 833 && c < 837)) return 11;
  if ((c >= 179 && c < 269) || (c >= 445 && c < 535) || (c >= 837 && c < 927)) return 12;
  if ((c >= 269 && c < 445) || (c >= 535 && c < 711) || (c >= 927 && c < 1103)) return 13;
  if (c >= 1219 && c < 1226) return 14;
  if (c >= 1237 && c < 1259) return 15;
  if (c >= 1299 && c < 1307) return 16;
  if ((c >= 1307 && c < 1329) || (c >= 1103 && c < 1125)) return 17;
  if ((c >= 1205 && c < 1219) || (c >= 1269 && c < 1291) || c >= 1350) return 18;
  return 19;
}
constexpr auto families = []() {
  std::array<uint8_t, 1362> f{};
  for (unsigned i = 0; i < f.size(); ++i) f[i] = uint8_t(familyOf(i));
  return f;
}();

// Five frozen predicates on the syntax production, independent of source line numbers.
// The only sign split is eq1 vs gt1 within each of the two four-context sets.
inline bool laterSite(unsigned c)
{
  switch (families[c])
  {
  case 5: return (c >= 45 && c < 54) || c == 55 || (c >= 58 && c < 66);
  case 6: return c == 87 || (c >= 89 && c <= 105);
  case 16: return ((c - 1299) & 1) == 0;
  case 18: return c < 1219 || (c >= 1278 && c != 1284 && c < 1291) || c >= 1352;
  case 19: return c == 107 || c == 108 || c == 1203 || c == 1204 ||
                  (c >= 1227 && c <= 1236) || c == 1291 || c == 1292 ||
                  (c >= 1329 && c < 1335) || c == 1336 || c == 1337 || (c >= 1343 && c <= 1345);
  default: return false;
  }
}
inline unsigned id(unsigned t) { return t >> 1; }
inline unsigned gr(unsigned t) { return t ? families[(t >> 1) - 1] + 1 : 0; }
inline unsigned delta(unsigned x, unsigned y) { return x && y ? 8u + x - y : 0u; }
inline unsigned clip(unsigned n, unsigned top=30) { return std::min(n, top); }
inline unsigned age(unsigned k, unsigned t) { return t ? bucket(k-t+1) : 0; }

#include "AtgPathTable.inc"
} // namespace

unsigned State::row(unsigned c, unsigned q, unsigned width)
{
  if (mode == 1) return AtgE4::row(q, c, history, 4);
  const bool emptyTU = c == 1223 && a.mask == 8;
  if (emptyTU && mode != 4) return 0;
  const unsigned g = families[c];
  const unsigned section = (mode >= 3 ? 20 : 0) + g;
  const int shift = AtgE4::delta(c, history, 4);
  int sum = shift;
  for (unsigned j = beginGroup[section]; j < beginGroup[section+1]; ++j)
  {
    unsigned i = roots[j];
    for (;;)
    {
      const unsigned z = nodes[i];
      if ((z & 255) == 255)
      {
        sum += int(z >> 8) - 48;
        break;
      }
      const unsigned value = feature(*this, c, q, g, shift, z & 255);
      i += value <= ((z >> 8) & 65535) ? 1 : z >> 24;
    }
  }
  const unsigned proposed = emptyTU ? 0 : AtgE4::odds[512 * (48 + std::clamp(sum, -48, 48)) + q];
  if (mode != 4) return proposed;
  const unsigned rows[3] = { q, AtgE4::odds[512 * (48 + shift) + q], proposed };
  return mix.choose(g, width, rows);
}

void State::push(unsigned c, unsigned q, unsigned x)
{
  if (mode >= 2)
  {
    const unsigned g = families[c];
    if (mode == 4) mix.observe(g, x);
    if (gr(token(0)) != g+1)
    {
      run = 0;
      external = token(0);
      preceding = lastRow;
    }
    if (mode >= 3)
    {
      // All support counts include only completed regular decisions in this prefix.
      if (a.node != prevNode) { previous = activity; activity = 0; }
      if (a.tu != prevTU || a.plane != prevPlane || a.node != prevNode)
        occupied = excess = visited = miss = 0;
      if (g == 12) { ++visited; occupied += x; miss = x ? 0 : miss + 1; }
      if (g == 13) excess += x;
      if (g == 12 || g == 13 || g == 8 || g == 9 || g == 11) activity += x;
      prevPlane = a.plane;
      prevShape = a.lw + a.lh;
    }
    ++run;
    if (!history || a.node != prevNode) ordinal = 0;
    if (!history || a.tu != prevTU) sinceGroup = 0;
    ++ordinal;
    ++sinceGroup;
    last[c] = ++tick;
    (x ? last1 : last0)[g] = tick;
    if (g == 12 && !x) sinceSig = tick;
    if (g == 13 && x) sinceGt = tick;
    lastRow = q;
    prevNode = a.node;
    prevTU = a.tu;
    epN = epWord = 0;
  }
  history = AtgE4::advance(history, c, x);
}
} // namespace AtgPath
#endif
