// Research observer. Emit bounded integer counts instead of coefficient traces.
#pragma once
#include "CommonLib/TsTemporal.h"
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>

namespace TsR87
{
inline int remaining(bool ts, bool marked, int pos, int last, int seen, int budget)
{
  const int k = ts ? last - pos : pos - last;
  return marked && !seen && k > 0 && k < 16 && budget >= k + (ts ? 4 : MAX_REG_BINS) ? k : 0;
}

struct Audit
{
  uint32_t hist[3][16][512][2]{};
  uint64_t charges[3][16]{};
  template<class Read>
  unsigned bin(const Ctx &ctx, unsigned id, unsigned family, unsigned left, Read read)
  {
    const unsigned raw=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id].state_est();
    const unsigned row=TsTemporal::arithmeticRow(id,raw);
    const unsigned value=read();
    ++hist[family][left][row][value];
    charges[family][left]+=TsTemporal::Price::at(row,value);
    return value;
  }

  ~Audit()
  {
    const char *name=std::getenv("HHI_R87_OUTPUT");
    if (!name) return;
    FILE *out=std::fopen(name,"wbx");
    if (!out) return;
    for (unsigned f=0;f<3;++f)
      for (unsigned k=0;k<16;++k)
      {
        for (unsigned j=0;j<512;++j)
        {
          const auto *v=hist[f][k][j];
          if(v[0] || v[1])std::fprintf(out,"%u %u %u %u %u\n",f,k,j,v[0],v[1]);
        }
        std::fprintf(out,"%u %u 512 %llu 0\n",f,k,(unsigned long long)charges[f][k]);
      }
    std::fclose(out);
  }
};
inline thread_local Audit audit;
}
