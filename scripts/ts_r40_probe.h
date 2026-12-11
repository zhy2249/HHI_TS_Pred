#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsNonemptySupport.h"
#include "CommonLib/TsLastMagnitude.h"
#include "CommonLib/TsDQHazard.h"
#include <cinttypes>
#include <map>

namespace TsR40
{
struct Row {uint64_t n=0,ones=0,changed=0,base=0,test=0,mix=0,pa=0,pb=0;};
struct Research
{
  int poc=-1,comp=0,dq=0;
  unsigned w=TsLastMagnitude::weights/2;
  std::map<std::array<int,4>,Row> rows;
  std::map<std::array<unsigned,4>,std::array<unsigned,2>> hist;
  std::array<unsigned,16> samples{};
  void reset(){w=TsLastMagnitude::weights/2;}
  void flush()
  {
    for(const auto &it:rows){const auto &k=it.first;const auto &v=it.second;
      std::fprintf(stderr,"R40_C %d %d %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
           " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",poc,k[0],k[1],k[2],k[3],v.n,v.ones,v.changed,v.base,v.test,v.mix,v.pa,v.pb);}
    rows.clear();
  }
  void begin(const TransformUnit &tu,CompID c)
  {
    if(poc!=tu.cu->slice->m_poc){flush();poc=tu.cu->slice->m_poc;}
    comp=int(c);dq=tu.cu->slice->m_depQuantEnabledIdc;
  }
  template<class Decoder> unsigned read(Decoder &dec,unsigned id,unsigned state,unsigned k)
  {
    if(!dq)return dec.decodeBin(id);
    const auto &parent=static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];
    const unsigned raw=parent.state(),e=state&1;
    const unsigned q=k==1?TsDQHazard::estimate(raw,e):raw;
    const unsigned mixed=TsLastMagnitude::forecast(w,raw,q),prior=w;
    if(q!=raw)TsWire::trace.offer(4,id,raw,q);
    const unsigned b=dec.decodeBin(id);
    if(k==1)w=TsLastMagnitude::posterior(w,raw,q,b);
    auto &v=rows[{comp,dq,int(k),int(e)}];++v.n;v.ones+=b;v.changed+=q!=raw;
    v.base+=TsNonemptySupport::Distribution::price(raw,b);v.test+=TsNonemptySupport::Distribution::price(q,b);
    v.mix+=TsNonemptySupport::Distribution::price(mixed,b);v.pa+=TsLastMagnitude::unit(raw);v.pb+=TsLastMagnitude::unit(q);
    ++hist[{unsigned(comp!=0)+2*unsigned(dq-1),k,state,raw>>6}][b];
    const unsigned index=e+2*int(k>1)+4*b+8*int(q!=raw);
    if(samples[index]<10)
    {
      ++samples[index];std::fprintf(stderr,"R40_V %u %u %u %u %u %u %u %u %u\n",
          raw,state,k,TsDQHazard::grid[raw>>6].root,q,prior,mixed,b,w);
    }
    return b;
  }
  ~Research(){flush();for(const auto &it:hist){const auto &k=it.first;std::fprintf(stderr,"R40_H %u %u %u %u %u %u\n",
       k[0],k[1],k[2],k[3],it.second[0],it.second[1]);}}
};
inline thread_local Research observed;
}
