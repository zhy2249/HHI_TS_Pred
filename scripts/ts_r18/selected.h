#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/TsFixedPrediction.h"
#include <cinttypes>
#include <mutex>

namespace TsR18Selected
{
constexpr uint64_t seed = 14695981039346656037ULL;
inline uint64_t add(uint64_t h,int x) { return (h^uint32_t(x))*1099511628211ULL; }

inline uint64_t append(uint64_t h,const TransformUnit &tu)
{
  const auto b = tu.getCoeffs(COMP_Y);
  h = add(add(h,b.width),b.height);
  for (unsigned y=0; y<b.height; ++y)
    for (unsigned x=0; x<b.width; ++x) { h=add(h,b.at(x,y)); }
  return h;
}

inline uint64_t key(const TransformUnit &tu)
{
  return append(add(add(add(seed,tu.cs->slice->m_poc),tu.Y().x),tu.Y().y),tu);
}

struct PictureCount
{
  uint64_t digest=seed;
  unsigned issued=0, missing=0, stale=0;
};

struct Totals
{
  unsigned count=0, edited=0, better=0, worse=0, lost=0;
  long double parent=0, rate=0, raw=0, gain=0, harm=0;
  void observe(const TransformUnit::LumaTrial &s,int m)
  {
    const double a=s.cost[0], b=s.cost[m+1];
    CHECK(!(a>=0 && a<MAX_DOUBLE/4 && b>=0 && b<MAX_DOUBLE/4),
          "Nonfinite or unavailable selected luma score");
    ++count;
    edited+=(s.edited>>m)&1;
    lost+=b>=s.prior;
    parent+=a;
    raw+=b-a;
    rate+=static_cast<long double>(s.rate[m+1])-s.rate[0];
    const double delta=std::min(s.prior,b)-std::min(s.prior,a);
    better+=delta<0;
    worse+=delta>0;
    if (delta<0) { gain-=delta; }
    if (delta>0) { harm+=delta; }
  }
};

struct Selection
{
  std::mutex lock;
  PictureCount pictures[32]{};
  Totals rows[3][2][2]{};

  ~Selection()
  {
    for (int p=0; p<32; ++p)
    {
      const auto &s=pictures[p];
      std::printf("@R18P %d %u %u %u %" PRIu64 "\n",p,s.issued,s.missing,s.stale,s.digest);
    }
    for (int m=0; m<3; ++m) for (int i=0; i<2; ++i) for (int o=0; o<2; ++o)
    {
      const auto &s=rows[m][i][o];
      std::printf("@R18Y %d %d %d %u %u %u %u %u %.20Lg %.20Lg %.20Lg %.20Lg %.20Lg\n",
                  m,i,4*o,s.count,s.edited,s.better,s.worse,s.lost,s.parent,s.rate,s.raw,s.gain,s.harm);
    }
  }
};

inline void record(const TransformUnit &tu)
{
  static Selection stats;
  std::lock_guard<std::mutex> guard(stats.lock);
  const int poc=tu.cs->slice->m_poc;
  CHECK(TsFixedPrediction::mode()!=1 || poc<0 || poc>=32,"Expected one 32-picture Current trajectory");
  auto &pic=stats.pictures[poc];
  ++pic.issued;
  pic.digest=append(pic.digest,tu);
  const auto &s=tu.tsLumaTrial;
  if (s.owner<0) { ++pic.missing; return; }
  if (s.key!=key(tu) || s.cost[0]>=s.prior) { ++pic.stale; return; }
  CHECK(s.owner!=0 && s.owner!=4,"Unexpected luma position");
  for (int m=0; m<3; ++m) { stats.rows[m][tu.cs->slice->isIntra()][s.owner/4].observe(s,m); }
}
}
