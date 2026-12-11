#pragma once
#include "CommonLib/Contexts.h"
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <unistd.h>

namespace TsR75
{
// Both normal decoders send the native integer fields over private pipes.
// Raw model state is neither hashed nor written to disk.
struct Recorder
{
  FILE *fd=nullptr;
  std::vector<uint32_t> data;
  Recorder()
  {
    const char *env=std::getenv("HHI_R75_FD");CHECK(!env,"missing CABAC state pipe");
    const int handle=dup(std::atoi(env));CHECK(handle<0,"invalid CABAC state pipe");
    fd=fdopen(handle,"wb");CHECK(!fd,"cannot open CABAC state pipe");
  }
  ~Recorder(){if(fd)std::fclose(fd);}
  void record(const Ctx &ctx,const BinStoreVector *spatial,int poc,unsigned address,unsigned exit,bool save)
  {
    const unsigned contexts=ContextSetCfg::NumberOfContexts;
    const unsigned rice=RExt__GOLOMB_RICE_ADAPTATION_STATISTICS_SETS;
    const auto &s=static_cast<const CtxStore<BinProbModel_Std>&>(ctx);
    const unsigned slots=spatial?unsigned(spatial->size()):0;
    data.clear();data.reserve(8+1+rice+3*contexts+2*slots);
    data.insert(data.end(),{0x75324354u,unsigned(poc),address,exit,unsigned(save),contexts,rice,slots});
    data.push_back(ctx.getBaseLevel());
    for(unsigned i=0;i<rice;++i)data.push_back(ctx.getGRAdaptStats(i));
    for(unsigned i=0;i<contexts;++i){
      const auto &m=s[i];const auto stored=m.getState(),used=m.getStateUsed();
      data.push_back(uint32_t(stored.first)|(uint32_t(stored.second)<<16));
      data.push_back(uint32_t(used.first)|(uint32_t(used.second)<<16));
      data.push_back(uint32_t(m.getWinSizes())|(uint32_t(m.getAdaptRateWeight())<<8)|
                     (uint32_t(m.getAdaptRateOffset(false))<<16)|(uint32_t(m.getAdaptRateOffset(true))<<24));
    }
    if(spatial)for(const auto &p:*spatial){data.push_back(p.ctxId);data.push_back(uint32_t(p.count)|(uint32_t(p.bins)<<8));}
    const size_t wrote=std::fwrite(data.data(),sizeof(uint32_t),data.size(),fd);CHECK(wrote!=data.size(),"CABAC checkpoint pipe closed");
    std::fflush(fd);
  }
};
inline thread_local Recorder observation;
}
