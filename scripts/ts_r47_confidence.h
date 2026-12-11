#pragma once
#include "CommonLib/CodingStructure.h"
#include <array>
#include <cstdio>
#include <map>
namespace TsR47
{
inline unsigned bucket(unsigned a,unsigned b)
{
  return unsigned(uint64_t(16)*(std::max(a,b)-std::min(a,b))/(a+b+2));
}
struct Research
{
  std::map<std::array<unsigned,4>,std::array<uint64_t,3>> counts;
  std::array<unsigned,32> sampled{};
  template<class Costs> void observe(const TransformUnit &tu,CompID c,unsigned magnitude,unsigned from,unsigned len,
        const Costs &cost,unsigned nativeRaw,unsigned bin,unsigned price)
  {
    CHECK(len<2 || (len&(len-1)),"invalid sign prefix");
    const auto begin=cost.begin()+from,mid=begin+len/2,end=begin+len;
    const unsigned lo=*std::min_element(begin,mid),hi=*std::min_element(mid,end);
    const unsigned a=lo>>SIGN_PRED_MAX_NUM,b=hi>>SIGN_PRED_MAX_NUM;
    const unsigned f=unsigned(magnitude>1)+2*unsigned(tu.cu->predMode==MODE_INTRA)+4*unsigned(c!=COMP_Y);
    const unsigned rem=floorLog2(len),g=bucket(a,b);
    auto &v=counts[{unsigned(tu.cu->slice->m_poc),f,rem,g}];++v[0];v[1]+=bin;v[2]+=price;
    const unsigned s=g/4+4*unsigned(rem>1)+8*bin+16*unsigned(c!=COMP_Y);
    if(sampled[s]++<8)std::fprintf(stderr,"R47_V %u %u %u %u %u %u %u %u %u %u\n",from,len,lo,hi,a,b,
                                   g,nativeRaw,bin,price);
  }
  ~Research(){for(const auto &e:counts){const auto &k=e.first;const auto &v=e.second;
    std::fprintf(stderr,"R47_H %u %u %u %u %llu %llu %llu\n",k[0],k[1],k[2],k[3],(unsigned long long)v[0],
      (unsigned long long)v[1],(unsigned long long)v[2]);}}
};
inline thread_local Research observed;
}
