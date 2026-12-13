// Before the real group is decoded the decoder's CG bitmap is purely historical.
#pragma once
#include "CommonLib/TsTemporal.h"
#include <cstdio>
#include <cstdlib>
namespace TsR89
{
struct Audit
{
  uint32_t counts[64][512][2]{};
  uint64_t cost[64]{};
  unsigned last=0;

  template<class Read>
  unsigned group(const Ctx &ctx,CoeffCodingContext &c,Read read)
  {
    const unsigned end=c.lastSubSet();
    const unsigned pos=c.minSubPos() >> c.log2CGSize();
    const bool pre=c.noneSigGroup();
    CHECK(end>63 || pos>end || (pre && pos==end),"unexpected CG domain");
    const unsigned k=pre?end-pos:0;
    const unsigned id=c.sigGroupCtxId(true);
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned row=TsTemporal::arithmeticRow(id,m.state_est());
    const unsigned bit=read();
    ++counts[k][row][bit];
    cost[k]+=TsTemporal::Price::at(row,bit);
    last=std::max(last,end);
    return bit;
  }

  ~Audit()
  {
    const char *name=std::getenv("HHI_R89_OUT");
    if (!name) return;
    FILE *out=std::fopen(name,"wbx");
    if (!out) return;
    for(unsigned k=0;k<64;++k)
    {
      for(unsigned j=0;j<512;++j)
      {
        auto v=counts[k][j];
        if(v[0] || v[1])std::fprintf(out,"%u %u %u %u\n",k,j,v[0],v[1]);
      }
      std::fprintf(out,"%u 512 %llu %u\n",k,(unsigned long long)cost[k],last);
    }
    std::fclose(out);
  }
};
inline thread_local Audit audit;
}
