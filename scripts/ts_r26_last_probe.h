#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/TsLastMagnitude.h"
#include "CommonLib/TsNonemptySupport.h"
#include <cinttypes>
#include <map>

namespace TsR26
{
struct Row
{
  uint64_t n=0,ones=0,changed=0,a=0,c=0,m=0,pa=0,pc=0,pm=0,saturated=0;
};
struct Research
{
  TsLastMagnitude::Model model;
  int poc=-1,component=0,dq=0;
  std::map<std::array<int,4>,Row> rows;
  std::array<unsigned,16> samples{};
  void reset() { model.reset(); }
  void flush()
  {
    for(const auto &it:rows)
    {
      const auto &k=it.first;const auto &v=it.second;
      std::fprintf(stderr,"R26_C %d %d %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
          " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",poc,k[0],k[1],k[2],k[3],
          v.n,v.ones,v.changed,v.a,v.c,v.m,v.pa,v.pc,v.pm,v.saturated);
    }
    rows.clear();
  }
  void begin(const TransformUnit &tu,CompID c)
  {
    if(tu.cu->slice->m_poc!=poc){flush();poc=tu.cu->slice->m_poc;}
    component=int(c);dq=tu.cu->slice->m_depQuantEnabledIdc;
  }
  struct Probe { TsLastMagnitude::Trial t; BinProbModel_Std before; unsigned id=0; bool record=false; };
  Probe enter(const Ctx &ctx,unsigned id,bool single,int k,unsigned offset)
  {
    CHECK(offset!=0,"Last coefficient has a spatial offset");
    auto t=model.enter(ctx,id,single);
    const unsigned kind=(k==1)+2*int(single)+4*int(component!=0)+8*int(t.mixed!=t.parent);
    const bool record=samples[kind]<12;
    if(record)++samples[kind];
#ifdef TS_RD_RECODE
    if(t.mixed!=t.parent)TsWire::trace.offer(4,id,t.parent,t.mixed);
#endif
    return {t,t.slot->state,id,record};
  }
  static void fields(const BinProbModel_Std &p)
  {
    auto a=p.getState(),e=p.getStateUsed();
    std::fprintf(stderr," %u %u %u %u %u %u %u %u",a.first,a.second,e.first,e.second,p.getWinSizes(),
              p.getAdaptRateWeight(),p.getAdaptRateOffset(0),p.getAdaptRateOffset(1));
  }
  void accept(const Probe &probe,unsigned bit,bool single,int k)
  {
    const auto &t=probe.t;const unsigned w=model.accept(t,bit);
    auto &v=rows[{component,dq,k,int(single)}];++v.n;v.ones+=bit;v.changed+=t.parent!=t.mixed;
    v.a+=TsNonemptySupport::Distribution::price(t.parent,bit);v.c+=TsNonemptySupport::Distribution::price(t.child,bit);
    v.m+=TsNonemptySupport::Distribution::price(t.mixed,bit);v.pa+=TsLastMagnitude::unit(t.parent);
    v.pc+=TsLastMagnitude::unit(t.child);v.pm+=TsLastMagnitude::unit(t.mixed);
    v.saturated+=w==1 || w==TsLastMagnitude::weights-1;
    if(probe.record)
    {
      std::fprintf(stderr,"R26_V %u %u %u %u %u %u",t.before,t.parent,t.child,t.mixed,bit,w);
      fields(probe.before);fields(t.slot->state);std::fputc('\n',stderr);
    }
  }
  ~Research(){flush();}
};
inline thread_local Research observed;
} // namespace TsR26
