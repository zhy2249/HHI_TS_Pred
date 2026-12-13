// Shadow pricing only. Each picture is independent of the DPB.
#pragma once
#include "ts_r99_prefix.h"

namespace TsR101
{
struct Gate
{
  int poc=-1;
  int64_t inner=0,outer=0;

  void start(int picture)
  {
    poc=picture;
    inner=outer=0;
  }
};
inline thread_local Gate gate;

struct Prefix
{
  int score=0;
  template<class Read>
  unsigned process(const Ctx &ctx, unsigned id, int index, int seen, Read read)
  {
    CHECK(index<0 || index>15 || seen<0 || seen>index || score< -1023*index || score>1023*index,
          "TS prefix out of range");
    CHECK(!TsTemporal::active.current || gate.poc!=TsTemporal::active.current->poc, "incorrect R101 reset");
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const int j=int(TsTemporal::arithmeticRow(id,m.state_est()));
    CHECK(j<0 || j>511, "invalid R92 row");
    static const int64_t k=TsR99::parameter();
    static const unsigned arm=[](){
      const char *v=std::getenv("HHI_R101_ARM");
      CHECK(!v || (v[0]!='0' && v[0]!='1') || v[1], "R101 arm required");
      return unsigned(v[0]-'0');
    }();
    const int b=TsR99::project(j,score,seen,k);
    const int c=(j+b+1)/2;
    const int edge=int(TsTemporalOnline::combine(j,b,gate.inner));
    const int mix=int(TsTemporalOnline::combine(edge,c,gate.outer));
    const int out=arm?mix:c;
    TsWire::trace.offer(28,id,64*j+32,64*out+32);
    const unsigned bit=read();
    const auto price=[&](int x){return TsTemporal::Price::at(unsigned(x),bit);};
    std::fprintf(stderr,"R101 %d %d %d %d %d %u %d %d %d %d %lld %lld %lld\n",
        gate.poc,index,seen,score,j,bit,b,c,edge,mix,(long long)gate.inner,
        (long long)gate.outer,(long long)(price(out)-price(j)));
    gate.inner=TsTemporalEvidence::advance(gate.inner,price(j)-price(b));
    gate.outer=TsTemporalEvidence::advance(gate.outer,price(edge)-price(c));
    if (!seen) score+=int(bit)*1024-(2*j+1);
    return bit;
  }
};
}
