#pragma once
#include "CommonLib/Contexts.h"
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <vector>

namespace TsR42
{
constexpr int families=18, trends=3, rows=512;
using Counts=std::array<uint64_t,2>;
using Histogram=std::array<std::array<std::array<std::array<Counts,rows>,trends>,families>,2>;

inline unsigned tilt(unsigned raw,int d)
{
  unsigned j=raw>>6, a=(64+std::max(d,0))*(2*j+1), b=(64+std::max(-d,0))*(1023-2*j);
  return 64*std::min(511u,512*a/(a+b))+(raw&63);
}

struct Research
{
  std::vector<int> classes;
  Histogram hist{};
  std::array<std::array<int,64>,families> weights{};
  std::array<std::array<std::array<int,rows>,trends>,families> table{};
  std::array<std::array<uint64_t,5>,families> picture{};
  std::array<unsigned,8> samples{};
  std::array<int,513> logs{};
  int segment=0;
  Research():classes(ContextSetCfg::NumberOfContexts,-1)
  {
    auto set=[&](CtxSet s,int f){for(unsigned i=s.Offset;i<s.Offset+s.Size;++i){
      CHECK(classes.at(i)!=-1,"overlapping residual contexts");classes.at(i)=f;}};
    set(Ctx::TsSigCoeffGroup,0);set(Ctx::TsSigCoeffGroupCtxSetSwitch,0);
    set(Ctx::TsSigFlag,1);set(Ctx::TsSigFlagCtxSetSwitch,1);
    set(Ctx::TsParFlag,2);set(Ctx::TsParFlagCtxSetSwitch,2);
    set(Ctx::TsLrg1Flag,3);set(Ctx::TsLrg1FlagCtxSetSwitch,3);
    set(Ctx::TsGtxFlag,4);set(Ctx::TsGtxFlagCtxSetSwitch,4);
    set(Ctx::TsResidualSign,5);set(Ctx::TsResidualSignCtxSetSwitch,5);
    for(int c=0;c<2;++c)
    {
      int p=6+6*c;set(Ctx::SigCoeffGroup[c],p);set(Ctx::SigCoeffGroupCtxSetSwitch[c],p);
      for(int i=c;i<6;i+=2){set(Ctx::SigFlag[i],p+1);set(Ctx::SigFlagNST[i],p+1);set(Ctx::SigFlagCtxSetSwitch[i],p+1);}
      constexpr int k[4]={3,1,2,4}; // Native ctxMapping for gt1,gt2,gt3,gt4+.
      for(int i=0;i<4;++i){int j=2*i+c,f=p+1+k[i];set(Ctx::GtxFlag[j],f);set(Ctx::GtxFlagNST[j],f);set(Ctx::GtxFlagCtxSetSwitch[j],f);}
    }
    for(unsigned i=1;i<logs.size();++i)logs[i]=int(std::lround(32768.*std::log2(double(i))));
#ifdef TS_R42_WIRE
    const char *path=std::getenv("HHI_R42_TABLE");CHECK(!path,"missing frozen odds table");
    std::ifstream in(path);int count=0,d;
    for(auto &f:table)for(auto &t:f)for(auto &x:t){CHECK(!(in>>d)||std::abs(d)>64,"bad R42 coefficient");x=d;++count;}
    CHECK(in>>d,"extra R42 coefficient");
#endif
  }
  void event(unsigned id,const BinProbModel_Std &m,unsigned r,unsigned lps,unsigned bit)
  {
    const int f=classes.at(id);if(f<0)return;
    const unsigned raw=m.state(),j=raw>>6;
    const auto u=m.getStateUsed();
    const int t=u.first<u.second?0:(u.first==u.second?1:2);
    const unsigned width=(bit==m.mps())?r-lps:lps;
    CHECK(!width || r>=logs.size() || width>=r || j!=m.state_est(),"invalid native arithmetic state");
    unsigned p=tilt(raw,table[f][t][j]);
#ifdef TS_R42_WIRE
    if(p!=raw)TsWire::trace.offer(f<6?4:8,id,raw,p);
#else
    ++hist[segment!=0][f][t][j][bit];
    ++weights[f].at(m.getAdaptRateWeight());
#endif
    auto &v=picture[f];++v[0];v[1]+=bit;v[2]+=m.estFracBits(bit);v[3]+=logs[r]-logs[width];v[4]+=p!=raw;
    unsigned key=(bit==m.mps())+2*(t==2)+4*(p!=raw);
    if(samples[key]++<10)
      std::fprintf(stderr,"R42_V %u %u %u %u %u %u %u %u %u %u %d %d %u\n",
        u.first,u.second,m.getAdaptRateWeight(),raw,id,r,lps,bit,width,j,t,table[f][t][j],p);
  }
  void finish()
  {
    for(int f=0;f<families;++f){auto &v=picture[f];if(v[0])
      std::fprintf(stderr,"R42_P %d %d %llu %llu %llu %llu %llu\n",segment,f,
        (unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2],
        (unsigned long long)v[3],(unsigned long long)v[4]);}
    ++segment;picture={};
  }
  ~Research()
  {
#ifndef TS_R42_WIRE
    for(int f=0;f<families;++f)for(unsigned w=0;w<weights[f].size();++w)if(weights[f][w])
      std::fprintf(stderr,"R42_W %d %u %d\n",f,w,weights[f][w]);
    for(int period=0;period<2;++period)for(int f=0;f<families;++f)for(int t=0;t<trends;++t)
      for(int j=0;j<rows;++j){auto &v=hist[period][f][t][j];if(v[0]+v[1])
        std::fprintf(stderr,"R42_H %d %d %d %d %llu %llu\n",period,f,t,j,(unsigned long long)v[0],(unsigned long long)v[1]);}
#endif
  }
};
inline thread_local Research observed;
}
