#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsLastMagnitude.h"
#include "CommonLib/TsNonemptySupport.h"
#include <cinttypes>
#include <map>

namespace TsR30
{
struct Row { uint64_t n=0,ones=0,changed=0,a=0,c=0,m=0,pa=0; };
struct Research
{
  TsLastMagnitude::PartitionModel<3> model;
  int poc=-1,comp=0,reverse=0;
  std::map<std::array<int,4>,Row> rows;
  std::map<std::array<unsigned,4>,std::array<unsigned,2>> hist;
  std::array<unsigned,12> samples{};
  void reset(){model.reset();}
  void flush()
  {
    for(const auto &it:rows)
    {
      const auto &k=it.first;const auto &v=it.second;
      std::fprintf(stderr,"R30_C %d %d %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
        " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",poc,k[0],k[1],k[2],k[3],v.n,v.ones,v.changed,v.a,v.c,v.m,v.pa);
    }
    rows.clear();
  }
  void begin(const TransformUnit &tu,CompID c)
  {
    if(poc!=tu.cu->slice->m_poc){flush();poc=tu.cu->slice->m_poc;}
    comp=int(c);reverse=int(tu.cu->slice->m_reverseLastSigCoeffFlag);
  }
  template<class Decoder> unsigned read(Decoder &decoder,unsigned id,unsigned x,unsigned k,unsigned maxX)
  {
    if(k>=maxX)return decoder.decodeBin(id);
    const unsigned category=x<k?0:x==k?1:2;
    const auto t=model.enter(decoder.getCtx(),id,category);
    if(t.mixed!=t.parent)TsWire::trace.offer(4,id,t.parent,t.mixed);
    const unsigned b=decoder.decodeBin(id),post=model.accept(t,b);
    auto &v=rows[{comp,reverse,int(k),int(category)}];
    ++v.n;v.ones+=b;v.changed+=t.mixed!=t.parent;v.pa+=TsLastMagnitude::unit(t.parent);
    v.a+=TsNonemptySupport::Distribution::price(t.parent,b);v.c+=TsNonemptySupport::Distribution::price(t.child,b);
    v.m+=TsNonemptySupport::Distribution::price(t.mixed,b);
    ++hist[{id,k,category,t.parent>>6}][b];
    const unsigned bucket=category+3*b+6*int(t.parent!=t.mixed);
    if(samples[bucket]<12)
    {
      ++samples[bucket];
      std::fprintf(stderr,"R30_V %u %u %u %u %u %u %u %u %u %u\n",maxX,x,k,category,
                   t.before,t.parent,t.child,t.mixed,b,post);
    }
    return b;
  }
  ~Research()
  {
    flush();
    for(const auto &it:hist)
    {const auto &k=it.first;std::fprintf(stderr,"R30_H %u %u %u %u %u %u\n",k[0],k[1],k[2],k[3],it.second[0],it.second[1]);}
  }
};
inline thread_local Research observed;
}
