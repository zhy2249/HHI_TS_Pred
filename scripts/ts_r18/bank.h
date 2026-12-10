// Private diagnostics only. Nothing in this header writes to the coding state.
#pragma once
#include "CommonLib/CodingStructure.h"
#include <cinttypes>
#include <cstring>
#include <mutex>

namespace TsR18Bank
{
inline uint64_t word(double value)
{
  uint64_t bits;
  std::memcpy(&bits,&value,sizeof(bits));
  return bits;
}

struct Row
{
  uint64_t trials=0, distinct=0, wins[4]{};
  long double parent=0, gain=0;
};

struct Statistics
{
  Row rows[2][8]{};
  bool sampled[2][8][4]{};
  std::mutex lock;

  ~Statistics()
  {
    for (int s=0; s<2; ++s)
      for (unsigned mask=1; mask<8; ++mask)
      {
        const auto &r=rows[s][mask];
        std::printf("@R18B %d %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
                    " %" PRIu64 " %.20Lg %.20Lg\n",s,mask,r.trials,r.distinct,r.wins[0],r.wins[1],
                    r.wins[2],r.wins[3],r.parent,r.gain);
      }
  }
};

inline void collect(const TransformUnit::LumaTrial &t,bool selected)
{
  static Statistics stats;
  std::lock_guard<std::mutex> guard(stats.lock);
  const double incumbent=std::min(t.prior,t.cost[0]);
  CHECK(!(incumbent>=0 && incumbent<MAX_DOUBLE/4),"No finite Current alternative");
  for (unsigned mask=1; mask<8; ++mask)
  {
    auto &row=stats.rows[selected][mask];
    ++row.trials;
    row.parent+=incumbent;
    unsigned seen=1;
    unsigned chosen=0;
    double best=incumbent;
    for (unsigned m=1; m<=3; ++m)
    {
      if (!(mask & (1u<<(m-1)))) { continue; }
      const unsigned code=1u<<t.representative[m-1];
      if (!(seen&code)) { ++row.distinct; }
      seen|=code;
      if (t.cost[m]<best) { chosen=m; best=t.cost[m]; }
    }
    ++row.wins[chosen];
    const double saving=incumbent-best;
    row.gain+=saving;
    if (stats.sampled[selected][mask][chosen]) { continue; }
    stats.sampled[selected][mask][chosen]=true;
    std::printf("@R18BW %d %u %" PRIu64, int(selected),mask,word(t.prior));
    for (double price:t.cost) { std::printf(" %" PRIu64,word(price)); }
    for (uint8_t code:t.representative) { std::printf(" %u",unsigned(code)); }
    std::printf(" %u %" PRIu64 "\n",chosen,word(saving));
  }
}
}
