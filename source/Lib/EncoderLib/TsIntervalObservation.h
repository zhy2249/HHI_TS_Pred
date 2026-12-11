// Bounded, opt-in statistics for fixed-q prices at the final Current writer.
#pragma once
#include "BinEncoder.h"
#include <array>
#include <cinttypes>
#include <cstdio>

namespace TsIntervalObservation
{
struct Row
{
  uint64_t tus = 0, anchor = 0, test = 0, cheaper = 0, dearer = 0;
};

struct Picture
{
  int poc = -1;
  std::array<Row, 3> rows{};
  void flush()
  {
    for (size_t c = 0; c < rows.size(); ++c)
    {
      const Row &v = rows[c];
      if (v.tus)
      {
        std::fprintf(stderr, "R20_J %d %zu %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                     poc, c, v.tus, v.anchor, v.test, v.cheaper, v.dearer);
      }
    }
    rows = {};
  }
  ~Picture() { flush(); }
};

inline void record(int poc, int component, uint64_t anchor, uint64_t test)
{
  static thread_local Picture p;
  if (poc != p.poc) { p.flush(); p.poc = poc; }
  Row &r = p.rows.at(component);
  ++r.tus;
  r.anchor += anchor;
  r.test += test;
  r.cheaper += test < anchor;
  r.dearer += test > anchor;
}

inline void compareStates(const Ctx &shadow, const Ctx &real)
{
  const auto &a = static_cast<const CtxStore<BinProbModel_Std> &>(shadow);
  const auto &b = static_cast<const CtxStore<BinProbModel_Std> &>(real);
  for (unsigned i = 0; i < ContextSetCfg::NumberOfContexts; ++i)
  {
    CHECK(a[i].getState() != b[i].getState() || a[i].getStateUsed() != b[i].getStateUsed() ||
          a[i].getWinSizes() != b[i].getWinSizes() || a[i].getAdaptRateWeight() != b[i].getAdaptRateWeight() ||
          a[i].getAdaptRateOffset(0) != b[i].getAdaptRateOffset(0) || a[i].getAdaptRateOffset(1) != b[i].getAdaptRateOffset(1),
          "Current replay disagrees with the real TU-exit probability state");
  }
}

inline void sample(int l, int u, int a, int rank)
{
  // Include rare dense, equal-neighbour and nonidentity cases without a coefficient log.
  static thread_local std::array<unsigned, 16> counts{};
  const unsigned kind = (l > 1) + 2 * (u > 1) + 4 * (l == u) + 8 * (rank != a);
  if (counts[kind] >= 16) { return; }
  ++counts[kind];
  std::fprintf(stderr, "R20_CHECK %d %d %d %d %d\n", l,u,a,rank, TsIntervalRank::decode(l,u,rank));
}
} // namespace TsIntervalObservation
