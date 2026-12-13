// Diagnostic branch on R92 input. Never changes the actual read or emitted SPS.
#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cerrno>
#include <algorithm>
#include "CommonLib/TsTemporal.h"

namespace TsR99
{
inline int64_t parameter()
{
  const char *arg = std::getenv("HHI_R99_K");
  CHECK(!arg || !*arg, "R99 requires a signed slope");
  char *end=nullptr;
  errno=0;
  const long long k=std::strtoll(arg,&end,10);
  CHECK(errno || !end || *end || k<-1073741824 || k>1073741824, "R99 slope exceeds proof domain");
  return int64_t(k);
}

inline int project(int j, int s, int seen, int64_t k)
{
  if (!seen) return j;
  const int p=2*j+1;
  const int64_t z=k*s*(p*(1024-p));
  const int d=int(((z<0?-z:z)+INT64_C(4294967296))>>33);
  return std::max(0,std::min(511,j+(z<0?-d:d)));
}

struct Prefix
{
  int score=0;
  template<class Read>
  unsigned process(const Ctx &ctx, unsigned id, int index, int seen, Read read)
  {
    CHECK(index<0 || index>15 || seen<0 || seen>index || score< -1023*index || score>1023*index,
          "TS prefix out of range");
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const int j=int(TsTemporal::arithmeticRow(id,m.state_est()));
    CHECK(j<0 || j>511, "invalid R92 row");
    static const int64_t k=parameter();
    const int q=project(j,score,seen,k);
    TsWire::trace.offer(28,id,64*j+32,64*q+32);
    const unsigned bit=read();
    const int64_t cost=TsTemporal::Price::at(q,bit)-TsTemporal::Price::at(j,bit);
    std::fprintf(stderr,"R99 %d %d %d %d %u %d %lld\n",index,seen,score,j,bit,q,(long long)cost);
    score+=int(bit)*1024-(2*j+1);
    return bit;
  }
};
}
