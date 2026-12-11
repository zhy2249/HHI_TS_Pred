#pragma once
#include "CommonLib/ContextModelling.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <unistd.h>
namespace TsR77
{
struct Capture
{
  std::array<int32_t,6> geometry{};
  FILE *fd=nullptr;
  Capture(){const char *s=std::getenv("HHI_R77_FD");CHECK(!s,"missing TS gate comparison pipe");fd=fdopen(dup(std::atoi(s)),"wb");CHECK(!fd,"invalid TS gate pipe");}
  ~Capture(){if(fd)std::fclose(fd);}
  void begin(const TransformUnit &tu,CompID c){
    const auto &a=tu.blocks[c];geometry={tu.cu->slice->m_poc,int(c),a.x,a.y,int(a.width),int(a.height)};
  }
  TCoeff inverse(CoeffCodingContext &g,int l,int u,TCoeff r,int p,int protection,int pos){
    CHECK(p!=-1 || protection!=0,"non-native TS predictor in Current audit");
    const TCoeff a=g.decDeriveModCoeff(l,u,r,p,protection);
    const int encoded=g.deriveModCoeff(l,u,a,false,p,protection);
    CHECK(encoded!=r || (encoded==1)!=(a==std::max(1,std::max(std::abs(l),std::abs(u)))),"native TS rank/gate changed");
    std::array<int32_t,13> ev={geometry[0],geometry[1],geometry[2],geometry[3],geometry[4],geometry[5],pos,l,u,int(r),int(a),encoded,int(encoded==1)};
    CHECK(std::fwrite(ev.data(),sizeof(int32_t),ev.size(),fd)!=ev.size(),"closed TS event pipe");
    return a;
  }
};
inline thread_local Capture observed;
}
