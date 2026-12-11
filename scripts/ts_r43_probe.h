#pragma once
#include <array>
#include <cstdio>
#include <map>
namespace TsR43
{
struct Research
{
  int poc=-1;
  std::map<std::array<unsigned,4>,std::array<uint64_t,3>> counts;
  std::array<unsigned,24> samples{};
  void flush()
  {
    for(const auto &pair:counts)
    {
      const auto &k=pair.first;const auto &v=pair.second;
      std::fprintf(stderr,"R43_H %d %u %u %u %u %llu %llu %llu\n",poc,k[0],k[1],k[2],k[3],
        (unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2]);
    }
    counts.clear();
  }
  void begin(int next){if(poc!=next){flush();poc=next;}}
  void note(unsigned c,unsigned kind,unsigned k,unsigned dyn,unsigned r)
  {
    CHECK(k>15 || dyn<8 || dyn>26 || poc<0,"unexpected real Rice domain");
    unsigned m=std::min(3u,k), unit=1u<<(k-m), heads=5u<<m;
    unsigned h=std::min(heads,r/unit);
    auto &v=counts[{c,kind,k,h}];++v[0];
    unsigned prefix=r>>k,length;
    if(prefix<5)length=1+k+prefix;
    else
    {
      unsigned t=0;while(t<32-dyn-5 && prefix-5>=((2u<<t)-1))++t;
      length=5+t+(t==32-dyn-5?dyn:t+k+1);
    }
    v[1]+=length;v[2]+=unsigned(k<=7 && (5u<<k)<(1u<<dyn));
    unsigned key=kind+6*unsigned(h==heads)+12*unsigned(k>1);
    if(samples.at(key)++<8)
      std::fprintf(stderr,"R43_V %u %u %u %u %u %u %u %u %u\n",
        kind,k,dyn,r,h,r%unit,length,kind==2?2u<<k:1u<<k,
        kind==2||kind==1?(r==(1u+unsigned(kind==2))*(1u<<k)?0:r<(1u+unsigned(kind==2))*(1u<<k)?r+1:r):r);
  }
  ~Research(){flush();}
};
inline thread_local Research observed;
}
