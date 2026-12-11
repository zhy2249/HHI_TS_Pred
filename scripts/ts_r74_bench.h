#pragma once
#include "CommonLib/TsSupportWords.h"
#include <algorithm>
#include <array>
#include <cstdio>
#include <ctime>
#include <vector>

namespace TsR74Bench
{
struct Rect {unsigned x,y,X,Y,value;};
struct Bench
{
  unsigned stride=0,rows=0,words=0;
  std::vector<uint8_t> previous;
  std::vector<Rect> reads,writes;
  struct Times {uint64_t direct=0,packed=0,store=0;};
  static uint64_t cpu()
  {
    timespec now{};if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&now)!=0)std::abort();
    return uint64_t(now.tv_sec)*1000000000+now.tv_nsec;
  }
  void inputs(const TsR61::Observation &o)
  {
    const auto &g=o.grids;stride=g[0].stride;rows=TsR61::ceilSite(g[0].height,g[0].step);words=(stride+63)/64;
    previous.assign(stride*rows,0);reads.clear();writes.clear();
    if(o.same)for(unsigned i=0;i<previous.size();++i)
      previous[i]=uint8_t(g[0].past[i]|(g[1].past[i]<<2)|(g[2].past[i]<<4));
  }
  template<bool UseWords> __attribute__((noinline)) uint64_t scan(const std::vector<uint64_t> &bits,unsigned offset) const
  {
    uint64_t sum=0;unsigned i=offset;
    for(unsigned j=0;j<reads.size();++j){
      const auto &r=reads[i];unsigned n=0;
      if constexpr(UseWords)n=TsSupportWords::count(bits,words,r.x,r.y,r.X,r.Y);
      else for(unsigned y=r.y;y<r.Y;++y){
        const auto *p=previous.data()+y*stride+r.x;
        for(unsigned x=r.x;x<r.X;++x)n+=*p++!=0;
      }
      sum+=n;if(++i==reads.size())i=0;
    }
    return sum;
  }
  __attribute__((noinline)) void store(std::vector<uint64_t> &bits,unsigned offset) const
  {
    std::fill(bits.begin(),bits.end(),0);unsigned i=offset;
    for(unsigned j=0;j<writes.size();++j){
      const auto &r=writes[i];TsSupportWords::mark(bits,words,r.x,r.y,r.X,r.Y);
      if(++i==writes.size())i=0;
    }
    // The probe replays the entire write set, including words not read by this picture.
    asm volatile("" : : "g"(bits.data()) : "memory");
  }
  void finish(int poc,const std::vector<uint64_t> &oldBits,const std::vector<uint64_t> &newBits)
  {
    if(poc<0)return;
    constexpr unsigned rounds=16;Times t;uint64_t expected=0;for(const auto &r:reads)expected+=r.value;
    std::vector<uint64_t> packed(words*rows);uint64_t checksum=0;
    for(unsigned trial=0;trial<rounds;++trial){
      unsigned start=reads.empty()?0:(17*trial+unsigned(poc))%reads.size();
      auto take=[&](bool useWords){
        auto before=cpu();const auto value=useWords?scan<true>(oldBits,start):scan<false>(oldBits,start);
        const auto elapsed=cpu()-before;CHECK(value!=expected,"real support replay changed its total");checksum+=value;
        (useWords?t.packed:t.direct)+=elapsed;
      };
      take((trial+poc)%2!=0);take((trial+poc)%2==0);
      const unsigned first=writes.empty()?0:(19*trial+unsigned(poc))%writes.size();
      auto begin=cpu();store(packed,first);t.store+=cpu()-begin;
      CHECK(packed!=newBits,"replayed union writes differ from all committed TU peaks");
    }
    CHECK(checksum!=2*rounds*expected,"unread timed support measurement");
    std::fprintf(stderr,"R74_TIME %d %u %zu %zu %llu %llu %llu\n",poc,rounds,reads.size(),writes.size(),
      (unsigned long long)t.direct,(unsigned long long)t.packed,(unsigned long long)t.store);
  }
};
}
