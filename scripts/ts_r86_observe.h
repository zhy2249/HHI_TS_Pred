// Real-time causal residual support observations before consuming the skip bin.
#pragma once
#include "CommonLib/TsTemporal.h"
#include <array>
#include <cstdio>
#include <cstdlib>
namespace TsR86Audit
{
struct Boundary
{
  FILE *file=nullptr;
  ~Boundary() { if (file) std::fclose(file); }

  template<class Read>
  unsigned skip(Ctx &ctx,unsigned id,const CompArea &area,Read read)
  {
    const auto &a=TsTemporal::active;
    CHECK(!a.current || !a.current->online,"inactive history");
    const auto &g=*a.current;
    const auto r=a.sites(area);
    CHECK(!r.size(),"empty CU");
    const int raw=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id].state_est();
    const int base=int(TsTemporal::arithmeticRow(id,raw));
    auto zero=[&](unsigned x,unsigned y){return int(g.level.at(y*g.stride+x)==0);};
    int l=-1,t=-1,ls=0,ts=0;
    if (r.x)
    {
      l=zero(r.x-1,r.y)+2*zero(r.x-1,r.Y-1);
      for(unsigned y=r.y; y<r.Y; ++y)ls+=zero(r.x-1,y);
    }
    if (r.y)
    {
      t=zero(r.x,r.y-1)+2*zero(r.X-1,r.y-1);
      for(unsigned x=r.x;x<r.X;++x)ts+=zero(x,r.y-1);
    }
    const unsigned k=id-Ctx::SkipFlag.Offset;
    CHECK(k>=Ctx::SkipFlag.Size || k>2,"unknown skip context");
    const unsigned bit=read();
    if (!file)
    {
      const char *path=std::getenv("HHI_R86_EDGE");
      CHECK(!path,"missing boundary path");
      file=std::fopen(path,"wbx");
      CHECK(!file,"missing boundary audit file");
    }
    const int32_t event[]={g.poc,int(r.x),int(r.y),int(r.X-r.x),int(r.Y-r.y),int(id),int(k),
                           base,int(bit),l,t,ls,ts};
    CHECK(std::fwrite(event,sizeof(event),1,file)!=1,"boundary write error");
    return bit;
  }
};
inline thread_local Boundary observed;
}
