#pragma once
#include <array>
#include <cstdint>
#include <limits>

namespace TsTemporalEvidence
{
// Q24 round-to-nearest mantissas for 2^(i/128). The exact integral root
// inequalities certifying each entry are checked by CheckTemporalEvidence.
inline constexpr std::array<uint32_t,128> mantissa={
  16777216, 16868315, 16959908, 17051999, 17144589, 17237683, 17331282, 17425389,
  17520007, 17615139, 17710787, 17806955, 17903645, 18000860, 18098603, 18196877,
  18295684, 18395028, 18494911, 18595336, 18696307, 18797826, 18899897, 19002521,
  19105703, 19209445, 19313750, 19418622, 19524063, 19630077, 19736666, 19843835,
  19951585, 20059920, 20168843, 20278358, 20388467, 20499175, 20610483, 20722396,
  20834917, 20948048, 21061794, 21176158, 21291142, 21406751, 21522987, 21639855,
  21757357, 21875498, 21994279, 22113706, 22233781, 22354509, 22475891, 22597933,
  22720638, 22844009, 22968049, 23092764, 23218155, 23344227, 23470984, 23598429,
  23726566, 23855399, 23984932, 24115168, 24246111, 24377765, 24510133, 24643221,
  24777031, 24911568, 25046835, 25182837, 25319578, 25457060, 25595290, 25734270,
  25874004, 26014497, 26155754, 26297777, 26440571, 26584141, 26728490, 26873623,
  27019544, 27166258, 27313768, 27462079, 27611195, 27761121, 27911861, 28063420,
  28215802, 28369011, 28523052, 28677929, 28833647, 28990211, 29147625, 29305894,
  29465022, 29625014, 29785875, 29947609, 30110222, 30273717, 30438101, 30603377,
  30769550, 30936625, 31104608, 31273503, 31443315, 31614049, 31785710, 31958304,
  32131834, 32306307, 32481727, 32658099, 32835430, 33013723, 33192984, 33373219
};
#if JVET_BJUT_TS_R92
// Quantized evidence spans 25 octaves. The last half-step before saturation
// rounds to index 3200, distinct from the saturated branch.
inline constexpr uint64_t scale = UINT64_C(1) << 24;
constexpr auto makeMinorityTable()
{
  std::array<uint32_t, 25 * 128 + 1> values{};
  for (unsigned z = 0; z < values.size(); ++z)
  {
    const uint64_t den = scale + (uint64_t(mantissa[z % 128]) << (z / 128));
    values[z] = uint32_t((scale * scale + den / 2) / den);
  }
  return values;
}
inline constexpr auto minority = makeMinorityTable();

inline unsigned blend(unsigned a, unsigned b, uint64_t w)
{
  // Fold the 64*j+32 centre and the Q24 half unit into a single bias.
  // The numerator is below 2^33, so it still needs a 64-bit temporary.
  return unsigned(((scale - w) * a + w * b + scale / 2 + scale / 128) >> 24);
}
#endif

inline unsigned weight(int64_t score)
{
  constexpr uint64_t scale=uint64_t(1)<<24;
  if(score>=25*32768)return unsigned(scale);
  if(score<=-25*32768)return 0;
  const unsigned magnitude=unsigned(score<0?-score:score);
  const unsigned z=(magnitude+128)/256;
#if JVET_BJUT_TS_R92
  const unsigned minor=minority[z];
#else
  const uint64_t denominator=scale+(uint64_t(mantissa[z%128])<<(z/128));
  const unsigned minor=unsigned((scale*scale+denominator/2)/denominator);
#endif
  return score<0?minor:unsigned(scale)-minor;
}
inline int64_t advance(int64_t score,int64_t difference)
{
  // Bound the operation for streams beyond any measured coding horizon.
  if(difference>0 && score>std::numeric_limits<int64_t>::max()-difference)return std::numeric_limits<int64_t>::max();
  if(difference<0 && score<std::numeric_limits<int64_t>::min()-difference)return std::numeric_limits<int64_t>::min();
  return score+difference;
}
}
