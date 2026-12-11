#pragma once
#include "CommonLib/TsR19Trial.h"
#if JVET_BJUT_TS_R19_MASK
#include "CommonLib/CodingStructure.h"
#include <cinttypes>
#include <mutex>

namespace TsR19
{
inline uint64_t signature(const TransformUnit &tu)
{
  uint64_t hash = 14695981039346656037ULL;
  const auto add = [&](int value) { hash = (hash ^ uint32_t(value)) * 1099511628211ULL; };
  add(tu.cs->slice->m_poc);
  add(tu.Y().x);
  add(tu.Y().y);
  const auto q = tu.getCoeffs(COMP_Y);
  add(q.width);
  add(q.height);
  for (unsigned y = 0; y < q.height; ++y)
    for (unsigned x = 0; x < q.width; ++x) { add(q.at(x, y)); }
  return hash;
}

struct Audit
{
  struct Row
  {
    uint64_t calls = 0, priced = 0, plans = 0, wins[4]{};
    long double incumbent = 0, saving = 0;

    void add(const TransformUnit::LumaOffer &offer)
    {
      ++calls;
      plans += offer.alternatives;
      ++wins[offer.winner];
      if (offer.incumbent < MAX_DOUBLE / 4)
      {
        ++priced;
        incumbent += offer.incumbent;
        saving += offer.incumbent - offer.best;
      }
    }
  };

  Row row[2][2]{};
  uint64_t untracked = 0, stale = 0;
  bool sampled[2][4][2]{};
  std::mutex lock;

  void witness(int owner, unsigned mask, double prior, const std::array<double, 4> &prices,
               const std::array<unsigned, 3> &representative, unsigned winner, double saving)
  {
    std::lock_guard<std::mutex> guard(lock);
    bool duplicate = false;
    for (unsigned i = 0; i < 3; ++i)
      if ((mask & (1U << i)) && representative[i] != i + 1) { duplicate = true; }
    bool &seen = sampled[owner == 4][winner][duplicate];
    if (seen) { return; }
    seen = true;
    const auto bits = [](double x) {
      uint64_t result;
      std::memcpy(&result, &x, sizeof(result));
      return result;
    };
    std::lock_guard<std::mutex> traceLock(traceOutputMutex());
    std::printf("@R19W 0 %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
                " %u %u %u %u %" PRIu64 "\n", mask, bits(prior), bits(prices[0]), bits(prices[1]),
                bits(prices[2]), bits(prices[3]), representative[0], representative[1], representative[2],
                winner, bits(saving));
  }

  void add(const TransformUnit &tu, bool issued)
  {
    std::lock_guard<std::mutex> guard(lock);
    if (issued)
    {
      if (tu.tsR19Offer.owner < 0) { ++untracked; return; }
      if (signature(tu) != tu.tsR19Offer.key) { ++stale; return; }
    }
    row[issued][tu.cs->slice->isIntra()].add(tu.tsR19Offer);
  }

  ~Audit()
  {
    for (unsigned scope = 0; scope < 2; ++scope)
      for (unsigned intra = 0; intra < 2; ++intra)
      {
        const auto &r = row[scope][intra];
        std::printf("@R19J %u %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
                    " %" PRIu64 " %" PRIu64 " %.20Lg %.20Lg\n",scope,intra,r.calls,r.priced,r.plans,
                    r.wins[0],r.wins[1],r.wins[2],r.wins[3],r.incumbent,r.saving);
      }
    std::printf("@R19C %" PRIu64 " %" PRIu64 "\n",untracked,stale);
  }
};

inline Audit &audit() { static Audit data; return data; }
}
#endif
