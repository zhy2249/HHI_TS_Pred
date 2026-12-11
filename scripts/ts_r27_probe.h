#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/TsNonemptySupport.h"
#include "CommonLib/TsTUScale.h"
#include <cinttypes>
#include <map>

namespace TsR27
{
struct TU
{
  uint64_t n=0,ones=0,changed=0,a=0,low=0,high=0,inner=0,outer=0;
  int64_t score=0,variance=0,correlation=0,bias=0;
};
struct Sum
{
  uint64_t tus=0,repeat=0,n=0,ones=0,changed=0,a=0,inner=0,outer=0,oracle=0;
  long double variance=0.,cross=0.,bias=0.;
};
struct Research
{
  TsTUScale::Family family[2];
  TU tu[2]{};
  int poc=-1,comp=0,dq=0;
  std::map<std::array<int,3>,Sum> rows;
  std::array<unsigned,16> samples{};
  void reset(){for(auto &f:family)f.resetStream();}
  void flush()
  {
    for(const auto &kv:rows)
    {
      const auto &k=kv.first;const auto &x=kv.second;
      std::fprintf(stderr,"R27_C %d %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
           " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %.0Lf %.0Lf %.0Lf\n",poc,k[0],k[1],k[2],
           x.tus,x.repeat,x.n,x.ones,x.changed,x.a,x.inner,x.outer,x.oracle,x.variance,x.cross,x.bias);
    }
    rows.clear();
  }
  void begin(const TransformUnit &x,CompID c)
  {
    if(poc!=x.cu->slice->m_poc){flush();poc=x.cu->slice->m_poc;}
    comp=int(c);dq=x.cu->slice->m_depQuantEnabledIdc;
    for(int i=0;i<2;++i){family[i].resetTU();tu[i]={};}
  }
  TsTUScale::Trial enter(int f,const Ctx &ctx,unsigned id)
  {
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    auto t=family[f].enter(m.state());
    if(t.final!=t.raw)TsWire::trace.offer(4u<<f,id,t.raw,t.final);
    return t;
  }
  void accept(int f,const TsTUScale::Trial &t,unsigned bit)
  {
    const auto &e=TsTUScale::prior[t.raw>>6];
    auto &r=tu[f];
    const int64_t residual=int64_t(32768*bit)-e.p;
    r.correlation+=2*r.score*residual;
    r.bias+=(32768-2*int64_t(e.p))*residual;
    r.score+=residual;
    r.variance+=int64_t(e.p)*(32768-e.p);
    auto cost=[&](unsigned state){return TsNonemptySupport::Distribution::price(state,bit);};
    ++r.n;r.ones+=bit;r.changed+=t.final!=t.raw;
    r.a+=cost(t.raw);r.low+=cost(e.low);r.high+=cost(e.high);r.inner+=cost(t.local);r.outer+=cost(t.final);
    family[f].accept(t,bit);
    const int key=f+2*int(t.first)+4*int(t.final!=t.raw)+8*int(bit);
    if(samples[key]++<12)
      std::fprintf(stderr,"R27_V %d %d %u %u %u %u %u %u %u %u %u %u\n",f,int(t.first),t.raw,e.low,e.high,t.inner,
           t.outer,t.local,t.final,bit,family[f].inner,family[f].outer);
  }
  void end()
  {
    for(int f=0;f<2;++f)
    {
      const auto &r=tu[f];if(!r.n)continue;
      CHECK(r.score*r.score-r.variance!=r.correlation+r.bias,"TU dispersion identity failed");
      auto &x=rows[{comp,dq,f}];
      ++x.tus;x.repeat+=r.n>=2;x.n+=r.n;x.ones+=r.ones;x.changed+=r.changed;x.a+=r.a;x.inner+=r.inner;x.outer+=r.outer;
      x.oracle+=r.a-std::min({r.a,r.low,r.high});x.variance+=r.variance;x.cross+=r.correlation;x.bias+=r.bias;
    }
  }
  ~Research(){flush();}
};
inline thread_local Research observed;
}
