// Included only by the isolated QuantRDOQ.cpp created by cf2_price.py.
#pragma once
#include <array>
#include <cstdio>
#include <cstring>

struct R16CF2PriceProbe
{
  using Counter = unsigned long long;
  struct Counts
  {
    Counter sites = 0, changed = 0, becameZero = 0, becameNonzero = 0, changedNonzero = 0;
    std::array<unsigned,7> sampled{};
  };
  std::array<Counts,3> component{};

  static Counter bits(double value)
  {
    Counter encoded;
    static_assert(sizeof(encoded) == sizeof(value), "requires binary64");
    std::memcpy(&encoded, &value, sizeof(encoded));
    return encoded;
  }

  bool record(int comp, unsigned first, unsigned bypass, bool last, unsigned round, int size)
  {
    auto &c = component[comp];
    ++c.sites;
    const bool changed = first != bypass;
    c.changed += changed;
    c.becameZero += changed && !first;
    c.becameNonzero += changed && !bypass;
    c.changedNonzero += changed && first && bypass;
    const unsigned stratum = changed ? (!first ? 0 : !bypass ? 1 : 2)
                                     : last ? 3 : !round ? 4 : size == 3 ? 5 : 6;
    if (c.sampled[stratum] >= 40) { return false; }
    ++c.sampled[stratum];
    return true;
  }

  ~R16CF2PriceProbe()
  {
    for (int comp=0; comp<3; ++comp)
    {
      const auto &c = component[comp];
      std::printf("@CF2TOT %d %llu %llu %llu %llu %llu\n", comp, c.sites, c.changed,
                  c.becameZero, c.becameNonzero, c.changedNonzero);
    }
  }
};

inline R16CF2PriceProbe &r16PriceProbe()
{
  static thread_local R16CF2PriceProbe probe;
  return probe;
}
