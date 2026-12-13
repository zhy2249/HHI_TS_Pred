#pragma once
#include "CommonLib/TsTemporal.h"
#include <cstdio>
#include <cstdlib>

// Causal order matters here, so keep one bounded eight-byte token per event.
namespace TsR94
{
struct Stream
{
  FILE *out=nullptr;
  ~Stream(){ if(out) std::fclose(out); }

  template<class Read>
  unsigned observe(const Ctx &ctx,unsigned id,const CompArea &area,bool previous,Read read)
  {
    if(area.compID==COMP_Y)return read();
    const auto &model=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned j=TsTemporal::arithmeticRow(id,model.state_est());
    const int poc=TsTemporal::active.current->poc;
    const unsigned family=area.compID==COMP_Cb?0:1+unsigned(previous);
    const unsigned n=area.width*area.height;
    CHECK(poc<0 || poc>64 || n==0 || n>16384 || j>=512,"unexpected short-stream state");
    const unsigned value=read();
    if (!out)
    {
      const char *path=std::getenv("HHI_R94_OUT");
      CHECK(!path,"missing observation path");
      out=std::fopen(path,"wbx");
      CHECK(!out,"cannot open output");
    }
    const uint16_t words[]={uint16_t(poc),uint16_t(family+4*value),uint16_t(n),uint16_t(j)};
    CHECK(std::fwrite(words,sizeof(words),1,out)!=1,"cannot emit CBF observation");
    return value;
  }
};
inline thread_local Stream stream;
}
