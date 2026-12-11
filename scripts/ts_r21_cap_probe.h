// Private Current decoder observer. Units are native fractional bits (1/32768).
#pragma once
#include <array>
#include <cinttypes>
#include <cstdio>

namespace TsParityCap
{
struct Counts
{
  uint64_t tus=0, changedTus=0, bins=0, flips=0, allCost=0, suffixCost=0;
};
struct Event { int left,above,amplitude,rank,bit,frac,flip; };

struct Capture
{
  bool active=false;
  int poc=-1, component=0;
  std::array<Counts,3> picture{};
  Counts tu{};
  std::array<Event,64> events{};
  std::array<unsigned,2> samples{};
  void flush()
  {
    for (size_t c=0;c<picture.size();++c)
    {
      const auto &n=picture[c];
      if (n.tus)
        std::fprintf(stderr,"R21_CAP %d %zu %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                     poc,c,n.tus,n.changedTus,n.bins,n.flips,n.allCost,n.suffixCost);
    }
    picture={};
  }
  void begin(int frame,int comp,bool use)
  {
    if (poc!=frame) { flush(); poc=frame; }
    active=use;
    component=comp;
    tu={};
  }
  void accept(int l,int u,int a,int r,int bit,int frac)
  {
    const int base=r & ~1;
    const bool flip=base>=2 && base+1<=32767 && base<=std::min(l,u) && base<std::max(l,u);
    CHECK(frac<0 || (r&1)!=bit || r!=TsFixedPrediction::remap(a,std::max(l,u)),"R21 native symbol mismatch");
    if (tu.bins<events.size()) { events[tu.bins]={l,u,a,r,bit,frac,int(flip)}; }
    ++tu.bins;
    tu.allCost+=frac;
    tu.flips+=flip;
    if (tu.flips) { tu.suffixCost+=frac; }
  }
  void finish()
  {
    if (!active) { return; }
    auto &p=picture[component];
    ++p.tus;
    p.changedTus+=tu.flips!=0;
    p.bins+=tu.bins; p.flips+=tu.flips; p.allCost+=tu.allCost; p.suffixCost+=tu.suffixCost;
    unsigned &cnt=samples[tu.flips!=0];
    if (tu.bins && tu.bins<=events.size() && cnt<12)
    {
      ++cnt;
      std::fprintf(stderr,"R21_TRACE %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64,
                   tu.bins,tu.flips,tu.allCost,tu.suffixCost);
      for (size_t i=0;i<tu.bins;++i)
      {
        const auto &v=events[i];
        std::fprintf(stderr," %d %d %d %d %d %d %d",v.left,v.above,v.amplitude,v.rank,v.bit,v.frac,v.flip);
      }
      std::fputc('\n',stderr);
    }
    active=false;
  }
  ~Capture() { flush(); }
};
inline thread_local Capture capture;
}
