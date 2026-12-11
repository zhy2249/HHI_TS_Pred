#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include "CommonLib/TsR13DecodeObservation.h"
#include <array>
#include <cinttypes>
#include <fstream>
#include <vector>

namespace TsR41Filter
{
inline int selection()
{
  static const int k=[](){const char *s=std::getenv("TS_R41_FILTER_K");return s?std::atoi(s):0;}();
  CHECK(k < -2 || k>2,"Invalid R41 filter strength");return k;
}
inline int phase()
{
  static const int p=[](){const char *s=std::getenv("TS_R41_PHASE_MODE");return s?std::atoi(s):0;}();
  CHECK(p<0 || p>2,"Invalid R41 state selection");return p;
}
inline uint64_t hash(uint64_t h,unsigned v){return (h^v)*UINT64_C(1099511628211);}
inline std::array<uint64_t,3> signature(Picture &p)
{
  std::array<uint64_t,3> out;auto rec=p.getRecoBuf();
  for(unsigned c=0;c<3;++c)
  {
    const auto plane=rec.get(CompID(c));uint64_t h=UINT64_C(14695981039346656037);
    for(unsigned y=0;y<plane.height;++y)for(unsigned x=0;x<plane.width;++x)h=hash(h,unsigned(plane.at(x,y)));
    out[c]=h;
  }
  return out;
}
struct Stamp {std::array<uint64_t,3> pre,final;};
inline const std::vector<Stamp>& control()
{
  static const auto s=[]{
    const char *path=std::getenv("TS_R41_STAMPS");CHECK(!path,"Missing control stamps");
    std::ifstream f(path);std::vector<Stamp> all;int poc=0;Stamp v;
    while(f>>poc>>v.pre[0]>>v.pre[1]>>v.pre[2]>>v.final[0]>>v.final[1]>>v.final[2])
    {CHECK(poc!=int(all.size()),"Bad control POC order");all.push_back(v);}
    CHECK(all.size()!=32,"Incomplete control signatures");return all;
  }();return s;
}
inline thread_local std::array<uint64_t,3> preHash{};
template<class Frame> void before(Picture &p,const Frame &f)
{
  preHash=signature(p);if(!selection())return;
  const auto &s=control().at(p.m_poc);CHECK(preHash!=s.pre,"Frozen reference history failed before current injection");
  const int index=selection()==-2?0:selection()==-1?1:selection()==1?2:3;
  auto y=p.getRecoBuf().Y();
  for(int row=0;row<int(y.height);++row)for(int col=0;col<int(y.width);++col)
  {const int i=row*y.width+col;if(f.tags[i]>=0)y.at(col,row)=Pel(int(y.at(col,row))+f.delta[index][i]);}
}
inline void finish(Picture &p)
{
  auto rec=p.getRecoBuf();
  if(!selection())
  {
    const auto post=signature(p);std::fprintf(stderr,"R41_STAMP %d",p.m_poc);
    for(auto v:preHash)std::fprintf(stderr," %" PRIu64,v);
    for(auto v:post)std::fprintf(stderr," %" PRIu64,v);
    std::fputc('\n',stderr);return;
  }
  const char *path=std::getenv("TS_R41_ANCHOR_YUV");CHECK(!path,"Missing frozen reference picture");
  std::ifstream file(path,std::ios::binary);CHECK(!file,"Cannot read frozen reference");
  size_t samples=0;for(unsigned c=0;c<3;++c){auto b=rec.get(CompID(c));samples+=b.width*b.height;}
  file.seekg(std::streamoff(2*samples*size_t(p.m_poc)));
  const auto *org=TsR13DecodeObservation::originalFrame(p);CHECK(!org,"Missing diagnostic original");
  for(unsigned c=0;c<3;++c)
  {
    auto plane=rec.get(CompID(c));std::vector<unsigned char> line(2*plane.width);
    uint64_t sse=0,base=0,changed=0,h=UINT64_C(14695981039346656037);
    for(unsigned y=0;y<plane.height;++y)
    {
      file.read(reinterpret_cast<char*>(line.data()),line.size());CHECK(!file,"Truncated frozen reference");
      for(unsigned x=0;x<plane.width;++x)
      {
        const int a=line[2*x]+(int(line[2*x+1])<<8),v=plane.at(x,y),o=org->plane[c][y*plane.width+x];
        h=hash(h,unsigned(a));int64_t e=a-o,f=v-o;base+=e*e;sse+=f*f;changed+=v!=a;plane.at(x,y)=Pel(a);
      }
    }
    CHECK(h!=control().at(p.m_poc).final[c],"Restored frame disagrees with signed Current control");
    std::fprintf(stderr,"R41_FILTER %d %u %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",p.m_poc,c,base,sse,changed);
  }
}
}
