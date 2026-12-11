#pragma once
#include "CommonLib/TsSparseDC.h"
#include <cinttypes>
#include <cstdlib>
#include <fstream>

namespace TsR33
{
using namespace TsSparseDC;
inline const std::vector<std::array<double,3>>& lambdas()
{
  static const auto all=[]{
    std::ifstream file(std::getenv("TS_R33_LAMBDA_TABLE"));CHECK(!file,"Missing R33 real lambda table");
    std::vector<std::array<double,3>> values;unsigned poc;std::string text[3];
    while(file>>poc>>text[0]>>text[1]>>text[2])
    {
      CHECK(poc!=values.size(),"Missing or unordered lambda");std::array<double,3> row;
      for(int i=0;i<3;++i){row[i]=std::stod(text[i]);CHECK(!std::isfinite(row[i]) || row[i]<=0,"Invalid encoder lambda");}
      values.push_back(row);
    }
    CHECK(values.size()!=32,"Unexpected diagnostic lambda population");return values;
  }();
  return all;
}
template<class Original> void inspect(Picture &pic,Original original)
{
  const auto &native=lambdas().at(pic.m_poc);auto rec=pic.getRecoBuf();
  static thread_local std::array<unsigned,12> sample{};
  static thread_local unsigned dpSamples=0;
  for(unsigned c=0;c<3;++c)
  {
    const auto id=CompID(c);const auto &plane=rec.get(id);const auto &range=pic.m_cs->slice->clpRng(id);
    const int lo=c==0?pic.m_cs->slice->m_lumaPelMin:range.min,hi=c==0?pic.m_cs->slice->m_lumaPelMax:range.max;
    const int64_t l=std::llround(native[c]*scale);
    CHECK(l<=0 || l>(INT64_C(1)<<36) || uint64_t(plane.width)*plane.height>(1u<<24) || hi-lo>4095,
          "Unsupported R33 integer objective domain");
    auto rect=areas(pic,id,3);
    std::vector<Choices> options;options.reserve(rect.size());
    for(const auto &r:rect)
    {
      auto org=[&](int x,int y){return original(c,x,y);};
      const auto v=choice(plane,org,r,lo,hi,l);options.push_back(v);
      unsigned &seen=sample[4*c+int(r.ts)*2+int(std::abs(v.full.d)>1)];
      if(seen<3 && r.w*r.h<=64)
      {
        ++seen;std::fprintf(stderr,"R33_D %d %d %" PRId64 " %d %d %" PRId64 " %" PRId64 " %d",
              lo,hi,l,v.unit.d,v.full.d,v.unit.distortion,v.full.distortion,r.w*r.h);
        for(int y=r.y;y<r.y+r.h;++y)for(int x=r.x;x<r.x+r.w;++x)
          std::fprintf(stderr," %d %d",int(plane.at(x,y)),org(x,y));
        std::fputc('\n',stderr);
      }
    }
    for(int mask:{1,2,3})for(int variable:{0,1})
    {
      std::vector<Action> actions;
      int64_t freeScore=0;
      for(size_t i=0;i<rect.size();++i)if(mask&(rect[i].ts?1:2))
      {
        const auto v=variable?options[i].full:options[i].unit;
        actions.push_back(v);freeScore+=std::max<int64_t>(0,v.score);
      }
      const auto p=solve(actions,l,true);
      unsigned maxAbs=0;for(const auto &e:p.entries)maxAbs=std::max(maxAbs,unsigned(std::abs(e.d)));
      std::fprintf(stderr,"R33_C %d %u %d %d %zu %zu %u %u %u %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 "\n",
        pic.m_poc,c,mask,variable,actions.size(),p.entries.size(),p.amp,p.gap,maxAbs,l,p.distortion,p.score,freeScore);
      if(dpSamples<40 && actions.size()>=4)
      {
        ++dpSamples;
        actions.resize(std::min<size_t>(32,actions.size()));const auto shortPlan=solve(actions,l,true);
        std::fprintf(stderr,"R33_P %" PRId64 " %zu %" PRId64 " %zu",l,actions.size(),shortPlan.score,shortPlan.entries.size());
        for(const auto &e:shortPlan.entries)std::fprintf(stderr," %d",e.index+1);
        for(const auto &a:actions)std::fprintf(stderr," %" PRId64,a.score);
        std::fputc('\n',stderr);
      }
    }
  }
}
}
