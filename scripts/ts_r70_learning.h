#pragma once
#include "CommonLib/TsTemporalOnline.h"
#include <map>
namespace TsR70
{
struct State
{
  std::array<std::array<TsTemporalOnline::Bank,11>,6> bank{};
  int64_t outer=0;
};
struct Tracker
{
  State warm,cold;
  int period=-1;
  std::map<std::array<int,3>,std::array<int64_t,16>> groups;
  void reset(){warm={};cold={};period=-1;}
  template<class Trial> void observe(const Trial &t,int poc,unsigned bit)
  {
    if(period!=poc/32){cold={};period=poc/32;}
    const auto &l=TsTemporalOnline::Prices::at(t.raw);
    auto price=[&](unsigned j){return TsTemporalOnline::Prices::price(j,bit);};
    auto eval=[&](State &s){
      auto &b=s.bank[t.cls][t.area];
      const unsigned f=TsTemporalOnline::forecast(b,l),v=TsTemporalOnline::combine(t.reference,f,s.outer);
      TsTemporalOnline::update(b,l,bit);
      s.outer=TsTemporalEvidence::advance(s.outer,price(t.reference)-price(f));
      return std::make_pair(f,v);
    };
    const auto w=eval(warm),c=eval(cold);
    CHECK(w.first!=t.indexed || w.second!=t.output || (poc<32 && w!=c),"optimized normal predictor differs on real gate");
    auto &g=groups[{poc,int(t.cls),int(t.area)}];++g[0];g[1]+=bit;g[2]+=price(t.raw);g[3]+=price(t.reference);
    g[4]+=price(w.first);g[5]+=price(w.second);g[6]+=price(c.first);g[7]+=price(c.second);g[8]+=w.second!=c.second;
    for(unsigned j=1;j<7;++j)g[8+j]+=l.advantage[bit][j];
    g[15]+=w.second!=t.raw;
  }
  ~Tracker()
  {
    for(const auto &kv:groups){
      std::fprintf(stderr,"R70_P %d %d %d",kv.first[0],kv.first[1],kv.first[2]);
      for(auto v:kv.second)std::fprintf(stderr," %lld",(long long)v);
      std::fputc('\n',stderr);
    }
  }
};
inline thread_local Tracker audit;
}
