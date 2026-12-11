#pragma once
#include "CommonLib/TsLastMagnitude.h"
#include "CommonLib/TsTemporalEvidence.h"
#ifdef TS_R70
#include "ts_r70_learning.h"
#endif
#include <array>
#include <map>

namespace TsR68
{
constexpr std::array<int,7> shifts={0,-32,32,-64,64,-128,128};
using Bank=std::array<int64_t,shifts.size()>;
using Rows=std::array<unsigned,shifts.size()>;
inline uint32_t mass(int64_t best,int64_t score)
{
  if(score<=std::numeric_limits<int64_t>::max()-25*32768 && best>=score+25*32768)return 0;
  const unsigned t=unsigned(best-score+128)/256,octave=(t+127)/128;
  const unsigned v=TsTemporalEvidence::mantissa[(128-t%128)%128];
  return octave?(v+(1u<<(octave-1)))>>octave:v;
}
inline unsigned predict(const Bank &bank,const Rows &rows)
{
  const int64_t best=*std::max_element(bank.begin(),bank.end());
  uint64_t sum=0,mix=0;
  for(size_t j=0;j<bank.size();++j){
    unsigned w=mass(best,bank[j]);sum+=w;mix+=uint64_t(w)*(64*rows[j]+32);
  }
  return unsigned((mix+sum/2)/sum)>>6;
}
inline unsigned combine(unsigned a,unsigned b,int64_t score)
{
  return TsLastMagnitude::forecast(TsTemporalEvidence::weight(score),64*a+32,64*b+32)>>6;
}
struct Online : private ProbModelTables
{
  std::array<Bank,6> coarse{};
  std::array<std::array<Bank,11>,6> fine{};
  std::array<int64_t,6> splitEvidence{};
  int64_t outerEvidence=0;
  std::map<std::array<int,3>,std::array<int64_t,10>> summary;
  std::array<unsigned,66> sampled{};
  static constexpr auto makeBanks()
  {
    std::array<Rows,512> result{};
    for(unsigned r=0;r<512;++r)for(unsigned k=0;k<shifts.size();++k){
      unsigned p=2*r+1,num=p*(256+shifts[k]),den=num+(1024-p)*(256-shifts[k]);
      unsigned q=unsigned((uint64_t(32768)*num+den/2)/den);
      result[r][k]=(q<1?1:q>32767?32767:q)>>6;
    }
    return result;
  }
  void reset()
  {
    coarse={};fine={};splitEvidence={};outerEvidence=0;
#ifdef TS_R70
    TsR70::audit.reset();
#endif
  }
  struct Trial {unsigned raw=0,reference=0,cls=0,area=0,pooled=0,indexed=0,nested=0,output=0;Rows alternatives{};};
  Trial before(unsigned raw,unsigned reference,unsigned cls,unsigned sites) const
  {
    static constexpr auto alternatives=makeBanks();
    Trial t;t.raw=raw>>6;t.reference=reference>>6;t.cls=cls;t.area=std::min(10,floorLog2(sites));t.alternatives=alternatives[t.raw];
    t.pooled=predict(coarse[cls],t.alternatives);t.indexed=predict(fine[cls][t.area],t.alternatives);
#ifdef TS_R69_DIRECT
    t.nested=t.indexed;
#else
    t.nested=combine(t.pooled,t.indexed,splitEvidence[cls]);
#endif
    t.output=combine(t.reference,t.nested,outerEvidence);
    return t;
  }
  void after(const Trial &t,int poc,unsigned bit)
  {
#ifdef TS_R70
    TsR70::audit.observe(t,poc,bit);
#endif
    const auto &r=t.alternatives;auto &c=coarse[t.cls];auto &f=fine[t.cls][t.area];auto &joint=splitEvidence[t.cls];
    if(sampled[11*t.cls+t.area]++<2){
      std::fprintf(stderr,"R68_V %u %u %u %lld %lld %u %u %u",t.raw,t.pooled,t.indexed,(long long)joint,(long long)outerEvidence,t.nested,t.reference,t.output);
      for(auto s:c)std::fprintf(stderr," %lld",(long long)s);
      for(auto s:f)std::fprintf(stderr," %lld",(long long)s);
      std::fputc('\n',stderr);
    }
    auto price=[&](unsigned j){return int64_t(m_binFracBits[j].intBits[bit]);};
#ifdef TS_WIRE_R76
    (void)poc;auto &s=summary[{0,int(t.cls),int(t.area)}];
#else
    auto &s=summary[{poc,int(t.cls),int(t.area)}];
#endif
    ++s[0];s[1]+=bit;
    s[2]+=price(t.raw);s[3]+=price(t.reference);s[4]+=price(t.pooled);s[5]+=price(t.indexed);
    s[6]+=price(t.nested);s[7]+=price(t.output);s[8]+=t.output!=t.raw;s[9]+=t.output!=t.reference;
    for(unsigned j=1;j<r.size();++j){
      const int64_t d=price(t.raw)-price(r[j]);c[j]=TsTemporalEvidence::advance(c[j],d);f[j]=TsTemporalEvidence::advance(f[j],d);
    }
    joint=TsTemporalEvidence::advance(joint,price(t.pooled)-price(t.indexed));
    outerEvidence=TsTemporalEvidence::advance(outerEvidence,price(t.reference)-price(t.nested));
  }
  ~Online()
  {
    for(const auto &it:summary){
      std::fprintf(stderr,"R68_P %d %d %d",it.first[0],it.first[1],it.first[2]);
      for(auto n:it.second)std::fprintf(stderr," %lld",(long long)n);
      std::fputc('\n',stderr);
    }
  }
};
inline thread_local Online observed;
}
