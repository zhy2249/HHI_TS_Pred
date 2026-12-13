#pragma once
#include <cstdint>
#include <array>

namespace TsR106
{
struct Moments
{
  int64_t u=0;
  uint64_t v=0;
  unsigned count=0;
};

constexpr uint64_t prior=UINT64_C(20099659687796);

inline int64_t coefficient(const Moments &s)
{
  const uint64_t d=prior+s.v;
  uint64_t a=uint64_t(s.u<0 ? -s.u : s.u);
  CHECK(a>=d || d>=(UINT64_C(1)<<63), "R106 divider range");
  uint64_t q=0;
  for (unsigned i=0;i<32;++i)
  {
    a*=2;
    q*=2;
    if (a>=d) {a-=d; ++q;}
  }
  if (s.u<0 ? 2*a>d : 2*a>=d) ++q;
  CHECK(q>1073741824,"R106 slope outside proof domain");
  return s.u<0 ? -int64_t(q) : int64_t(q);
}

// Private to one bounded, single-layer, single-slice RA replay process.
struct History
{
  std::array<Moments,12> states{};
  Moments *slot=nullptr;
  int64_t k=0;
  int poc=-1;
  unsigned tid=0;

  void enter(int p,unsigned layer)
  {
    CHECK(p<0 || p>64 || layer>=6,"not a registered short RA window");
    poc=p;
    tid=layer;
    slot=nullptr;
    if (!p)
    {
      states={};
      k=0;
      return;
    }
    slot=&states[6*((p-1)/32)+tid];
    k=coefficient(*slot);
    std::fprintf(stderr,"R106_P %d %u %lld %llu %lld\n",poc,tid,(long long)slot->u,
                 (unsigned long long)slot->v,(long long)k);
  }

  void record(int s,unsigned p,unsigned b)
  {
    CHECK(!slot || slot->count>=(1u<<22) || s< -1024 || s>1024 || p>1023 || !p || b>1,
          "R106 moment domain");
    ++slot->count;
    slot->u+=int64_t(s)*(int(b)*1024-int(p));
    slot->v+=uint64_t(s*s)*p*(1024-p);
  }
};
inline thread_local History state;
}
