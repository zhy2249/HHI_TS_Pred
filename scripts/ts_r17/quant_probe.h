// Private QuantRDOQ observer. Sample at most 24 positions in each
// component, bound, regular price regime, last flag and winner class.
#pragma once
#include <cinttypes>
#include <cstring>

struct R17QuantProbe
{
  uint64_t positions[3]{},exchanges[3]{},nonzero[3]{},nonzeroExchanged[3]{};
  unsigned sampled[3][3][2][2][3]{};

  static uint64_t bits(double x)
  {
    uint64_t out;
    static_assert(sizeof(out)==sizeof(x));
    std::memcpy(&out,&x,sizeof(out));
    return out;
  }

  bool visit(int c,TsR17::Bound tag,bool full,bool inferred,int rank,bool changed)
  {
    ++positions[c];
    exchanges[c]+=changed;
    nonzero[c]+=rank!=0;
    nonzeroExchanged[c]+=rank!=0 && changed;
    auto &n=sampled[c][tag][full][inferred][std::min(2,rank)];
    if (n>=24) { return false; }
    ++n;
    return true;
  }

  ~R17QuantProbe()
  {
    for (int c=0;c<3;++c)
      std::printf("@R17QC %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                  c,positions[c],exchanges[c],nonzero[c],nonzeroExchanged[c]);
  }
};

inline R17QuantProbe &r17QuantProbe()
{
  static R17QuantProbe p;
  return p;
}
