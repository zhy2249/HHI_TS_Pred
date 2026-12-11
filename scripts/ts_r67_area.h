#pragma once
#include "ts_r61_reference.h"
#include <map>
namespace TsR67
{
struct Research
{
  std::map<std::array<int,5>,std::array<uint64_t,2>> hist;
  std::array<unsigned,5*11*6> samples{};
  std::array<std::array<std::array<int,6>,16>,5> table{};
  Research()
  {
#ifdef TS_R67_WIRE
    const char *path=std::getenv("HHI_R67_TABLE");CHECK(!path,"missing support-area table");
    std::ifstream in(path);int more;
    for(auto &f:table)for(auto &r:f)for(auto &s:r){CHECK(!(in>>s) || std::abs(s)>255,"bad support-area shift");}
    CHECK(in>>more,"trailing support-area table");
#endif
  }
  static unsigned group(unsigned n){return n?std::min(10,floorLog2(n)):16;}
  void record(int poc,int f,unsigned n,unsigned k,unsigned kind,unsigned raw,unsigned bit)
  {
    unsigned g=group(n);
#ifndef TS_R67_WIRE
    ++hist[{int(poc!=0),f,int(g),int(kind),int(raw>>6)}][bit];
#endif
    if(n && samples[(f*11+g)*6+kind]++<2)
      std::fprintf(stderr,"R67_V %u %u %u %u %u %u\n",n,k,kind,g,raw,bit);
  }
  ~Research()
  {
#ifndef TS_R67_WIRE
    for(const auto &kv:hist){
      std::fprintf(stderr,"R67_H");for(int k:kv.first)std::fprintf(stderr," %d",k);
      std::fprintf(stderr," %llu %llu\n",(unsigned long long)kv.second[0],(unsigned long long)kv.second[1]);
    }
#endif
  }
};
inline thread_local Research observed;
}
