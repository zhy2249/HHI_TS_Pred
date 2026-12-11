#pragma once
#include "ts_r61_reference.h"
namespace TsR64
{
struct Spatial
{
  std::vector<uint8_t> previous,current;
  std::vector<uint32_t> prefix;
  unsigned stride=0,height=0;
  int poc=-1;
  std::array<std::array<int,5>,5> offsets{};
  using Pair=std::array<uint64_t,2>;
  std::array<std::array<std::array<Pair,512>,5>,5> hist{};
  std::array<unsigned,25> samples{};
  Spatial()
  {
#ifdef TS_R64_WIRE
    const auto path=std::getenv("HHI_R64_TABLE");CHECK(!path,"missing ternary skip table");std::ifstream in(path);int extra;
    for(auto &f:offsets)for(int &v:f){CHECK(!(in>>v)||std::abs(v)>255,"bad ternary skip offset");}
    CHECK(in>>extra,"trailing skip offset");
#endif
  }
  void begin()
  {
    const auto &b=TsR61::observed;
    if(poc==b.poc)return;
    const auto &g=b.grids[0];stride=g.stride;height=TsR61::ceilSite(g.height,g.step);
    if(b.same)current.swap(previous);else previous.clear();
    current.assign(stride*height,0);prefix.clear();poc=b.poc;
  }
  void prepare()
  {
    if(!prefix.empty())return;
    const auto &g=TsR61::observed.grids;CHECK(previous.size()!=stride*height,"previous skip grid missing");
    prefix.assign((stride+1)*(height+1),0);
    for(unsigned y=0;y<height;++y){
      unsigned row=0;
      for(unsigned x=0;x<stride;++x){
        auto i=y*stride+x;bool z=previous[i];
        CHECK(z && (g[0].past.at(i) || g[1].past.at(i) || g[2].past.at(i)),"skip and transmitted residual coexist on grid");
        row+=z;prefix[(y+1)*(stride+1)+x+1]=prefix[y*(stride+1)+x+1]+row;
      }
    }
  }
  unsigned measure(unsigned x,unsigned y,unsigned X,unsigned Y)
  {
    prepare();unsigned s=stride+1;
    unsigned count=prefix.at(Y*s+X)+prefix.at(y*s+x)-prefix.at(Y*s+x)-prefix.at(y*s+X);
#ifndef TS_R64_WIRE
    unsigned direct=0;for(unsigned j=y;j<Y;++j)for(unsigned i=x;i<X;++i)direct+=previous[j*stride+i];
    CHECK(direct!=count,"skip area does not match preceding decoded decisions");
#endif
    return count;
  }
  void commit(unsigned x,unsigned y,unsigned X,unsigned Y)
  {
    for(unsigned j=y;j<Y;++j){
      auto p=current.begin()+j*stride+x;std::fill(p,p+X-x,1);
    }
  }
  void event(unsigned n,unsigned k,unsigned s,unsigned nzBand,unsigned skipBand,unsigned raw,unsigned bit)
  {
    ++hist[nzBand][skipBand][raw>>6][bit];CHECK(k+s>n,"incompatible prior categories");
    if(samples[nzBand*5+skipBand]++<4)
      std::fprintf(stderr,"R64_V %u %u %u %u %u %u %u\n",n,k,s,nzBand,skipBand,raw,bit);
  }
  ~Spatial()
  {
#ifndef TS_R64_WIRE
    for(int i=0;i<5;++i)for(int k=0;k<5;++k)for(int j=0;j<512;++j){
      auto &v=hist[i][k][j];if(v[0]+v[1])std::fprintf(stderr,"R64_H %d %d %d %llu %llu\n",i,k,j,(unsigned long long)v[0],(unsigned long long)v[1]);
    }
#endif
  }
};
inline thread_local Spatial observed;
}
