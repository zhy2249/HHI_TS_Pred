// Compare production arithmetic against the frozen pre-R95 integer expressions.
#include "TsTemporalEvidence.h"
#include <array>
#include <climits>
#include <cstdio>

static unsigned prior(int64_t score)
{
  constexpr uint64_t scale = uint64_t(1) << 24;
  if (score >= 25 * 32768) return unsigned(scale);
  if (score <= -25 * 32768) return 0;
  const unsigned magnitude=unsigned(score<0 ? -score : score);
  const unsigned z=(magnitude+128)/256;
  const uint64_t den=scale+(uint64_t(TsTemporalEvidence::mantissa[z%128])<<(z/128));
  const unsigned v=unsigned((scale*scale+den/2)/den);
  return score<0?v:unsigned(scale)-v;
}

int main()
{
  using TsTemporalEvidence::weight;
  constexpr uint64_t W=uint64_t(1)<<24;
  for (int64_t s=-819200;s<=819200;++s)
    if (weight(s)!=prior(s)) return 1;
  for (int64_t s : {INT64_MIN,INT64_MAX})
    if (weight(s)!=prior(s)) return 2;
  uint64_t checked=0;
  for (int delta=-511;delta<=511;++delta)
  {
    // The mix is translation invariant; check both extreme row pairs for each difference.
    for (unsigned a : {delta<0 ? unsigned(-delta) : 0u,delta>0 ? 511u-unsigned(delta) : 511u})
    {
      unsigned b=unsigned(int(a)+delta);
      for (unsigned i=0;i<=3200;++i)
        for (int sign : {-1,1})
        {
          int s=sign*int(i==3200?819199:i*256);
          uint64_t w=weight(s);
          const unsigned row=unsigned((((W-w)*(64*a+32)+w*(64*b+32)+W/2)/W)>>6);
          if (row!=TsTemporalEvidence::blend(a,b,w) || row>=512) return 3;
          ++checked;
        }
    }
  }
  std::printf("scores=1638403 blends=%llu\n",(unsigned long long)checked);
}
