#pragma once
#include "ts_residual_families.h"
#ifdef TS_R61_WIRE
#include "ts_wire_trace.h"
#endif
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <fstream>

namespace TsR61
{
constexpr int families=18, previousClasses=4, noReference=3;
struct Grid
{
  unsigned width=0,height=0,stride=0,step=0;
  std::vector<uint8_t> past,now;
};
inline unsigned ceilSite(unsigned x,unsigned step) {return (x+step-1)/step;}
inline unsigned median(unsigned z,unsigned u,unsigned v) {return u+v<=z?0:v<=z+u?1:2;}
inline unsigned partition(unsigned raw,int shift)
{
  if(!shift)return raw;
  unsigned p=2*(raw>>6)+1,num=p*(256+shift),den=num+(1024-p)*(256-shift);
  unsigned q=std::clamp(unsigned((uint64_t(32768)*num+den/2)/den),1u,32767u);
  return (q>>6)==(raw>>6)?raw:q;
}
#ifdef TS_R61_ACTIVE
#include "ts_r61_frozen.h"
inline thread_local std::array<unsigned,16> spsMasks{};
#ifdef TS_R67_ACTIVE
inline thread_local std::array<unsigned,16> areaModels{};
#endif
#endif
struct Observation
{
  int poc=-1,layer=-1;
  bool same=false,available=false,inside=false;
  unsigned condition=noReference;
  std::array<Grid,3> grids;
  std::vector<int> family=tsResidualFamilies();
  using Pair=std::array<uint64_t,2>;
  std::array<std::array<std::array<std::array<Pair,512>,previousClasses>,families>,2> counts{};
  std::array<std::array<uint64_t,3>,families> picture{};
  std::array<unsigned,27> witnessed{};
  unsigned x0=0,y0=0,x1=0,y1=0,width=0,height=0;
  std::array<unsigned,3> sites{};
#ifdef TS_R61_WIRE
  std::array<std::array<int,3>,families> shifts{};
  Observation()
  {
    const char *table=std::getenv("HHI_R61_TABLE");CHECK(!table,"missing temporal amplitude table");
    std::ifstream in(table);int extra;
    for(auto &f:shifts)for(auto &v:f){CHECK(!(in>>v) || std::abs(v)>255,"invalid temporal amplitude table");}
    CHECK(in>>extra,"trailing temporal shifts");
  }
#endif
#ifdef TS_R61_ACTIVE
  unsigned activeMask=0;
#ifdef TS_R67_ACTIVE
  unsigned areaModel=0;
#endif
  void split(unsigned id,const BinProbModel_Std &native,unsigned range,unsigned &mps,uint32_t &lps) const
  {
    if(!inside || !activeMask || condition>=3)return;
    const int f=family.at(id);
    if(f<0 || !(activeMask&(f<6?1u:2u)))return;
    unsigned q=partition(native.state(),frozen[f][condition]);
    if(q==native.state())return;
    BinProbModel_Std alt;
    alt.setAdaptRateWeight(18);alt.setStateUsed({uint16_t(q),uint16_t(q)});
    mps=alt.mps();lps=alt.getLPS(range);
  }
#endif
  void flush()
  {
    if(poc<0)return;
    for(int f=0;f<families;++f){
      const auto &a=picture[f];if(a[0])std::fprintf(stderr,"R61_P %d %d %llu %llu %llu\n",poc,f,
        (unsigned long long)a[0],(unsigned long long)a[1],(unsigned long long)a[2]);
    }
    picture={};
  }
  void begin(const CodingStructure &cs)
  {
    const auto &s=*cs.slice;const auto &pic=*cs.picture;
#ifdef TS_R61_ACTIVE
    activeMask=spsMasks.at(cs.sps->m_spsId);
#ifdef TS_R67_ACTIVE
    areaModel=areaModels.at(cs.sps->m_spsId);
#endif
#endif
    if(poc!=s.m_poc || layer!=pic.m_layerId){
      CHECK(inside,"previous TU still active");flush();
      same=poc>=0 && s.m_poc==poc+1 && layer==pic.m_layerId && !s.isIRAP();
      poc=s.m_poc;layer=pic.m_layerId;
      const auto buf=pic.getRecoBuf();
      for(unsigned c=0;c<buf.bufs.size();++c){
        auto &g=grids[c];const auto &plane=buf.get(CompID(c));
        if(same && (plane.width!=g.width || plane.height!=g.height))same=false;
      }
      for(unsigned c=0;c<buf.bufs.size();++c){
        auto &g=grids[c];const auto &plane=buf.get(CompID(c));
        g.step=c==COMP_Y?4:2;g.width=plane.width;g.height=plane.height;g.stride=ceilSite(g.width,g.step);
        if(same)g.now.swap(g.past);else g.past.clear();
        g.now.assign(g.stride*ceilSite(g.height,g.step),0);
      }
    }
    available=false;
    if(same && !s.isIntra())for(unsigned l=0;l<2;++l)for(int r=0;r<s.m_numRefIdx[l];++r){
      const auto *ref=s.getRefPic(RefPicList(l),r);
      available|=ref && ref->m_layerId==layer && ref->m_poc==poc-1;
    }
  }
  void enter(const TransformUnit &tu,CompID c)
  {
    CHECK(inside || poc!=tu.cu->slice->m_poc,"inconsistent residual scope");inside=true;
    const auto &g=grids[c];const auto &a=tu.blocks[c];
    unsigned x=std::min(unsigned(a.x),g.width),y=std::min(unsigned(a.y),g.height);
    width=std::min(unsigned(a.x)+a.width,g.width)-x;height=std::min(unsigned(a.y)+a.height,g.height)-y;
    x0=ceilSite(x,g.step);x1=ceilSite(x+width,g.step);y0=ceilSite(y,g.step);y1=ceilSite(y+height,g.step);
    sites={};condition=noReference;
    if(available && x0<x1 && y0<y1){
      for(unsigned j=y0;j<y1;++j)for(unsigned i=x0;i<x1;++i)++sites.at(g.past.at(j*g.stride+i));
      condition=median(sites[0],sites[1],sites[2]);
    }
  }
  void leave(const TransformUnit &tu,CompID c)
  {
    CHECK(!inside,"missing temporal residual scope");inside=false;
    auto q=tu.getCoeffs(c);unsigned value=0;
    for(unsigned y=0;y<q.height && value<2;++y)for(unsigned x=0;x<q.width && value<2;++x)
      value=std::max(value,unsigned(std::min(2,std::abs(int(q.at(x,y))))));
    auto &g=grids[c];
    for(unsigned y=y0;y<y1;++y)for(unsigned x=x0;x<x1;++x){
      auto &s=g.now.at(y*g.stride+x);CHECK(s,"two coded TUs own one reference grid point");s=uint8_t(value);
    }
#if !defined(TS_R61_WIRE) && !defined(TS_R61_ACTIVE) && !defined(TS_R62)
    std::fprintf(stderr,"R61_B %d %d %u %u %u %u %u %u %u %u %u %u %u %u\n",poc,int(c),g.stride,ceilSite(g.height,g.step),
      x0,y0,x1,y1,value,condition,sites[0],sites[1],sites[2],unsigned(available));
#endif
    if(condition<3 && witnessed[9*unsigned(c)+3*condition+value]++<3){
      const auto &a=tu.blocks[c];
      std::fprintf(stderr,"R61_V %u %u %u %u %u %u %u %u %u %u %u %u %u %u",sites[0],sites[1],sites[2],
        condition,value,std::min(unsigned(a.x),g.width),std::min(unsigned(a.y),g.height),width,height,g.step,x0,y0,x1,y1);
      for(unsigned y=0;y<q.height;++y)for(unsigned x=0;x<q.width;++x)std::fprintf(stderr," %d",int(q.at(x,y)));
      std::fputc('\n',stderr);
    }
  }
  void event(unsigned id,const BinProbModel_Std &model,unsigned bit)
  {
    int f=family.at(id);if(f<0)return;
    CHECK(!inside,"amplitude bin outside residual ownership");
    unsigned raw=model.state(),row=raw>>6;
    CHECK(row!=model.state_est(),"inconsistent native row");
    auto &p=picture[f];++p[0];p[1]+=bit;p[2]+=model.estFracBits(bit);
#ifdef TS_R61_WIRE
    if(condition<3){
      unsigned q=partition(raw,shifts[f][condition]);
#ifdef TS_WIRE_R66
      if(q!=raw)TsWire::trace.offer(8,id,raw,q);
#else
      if(q!=raw)TsWire::trace.offer(f<6?4:8,id,raw,q);
#endif
    }
#else
    ++counts[poc!=0][f][condition][row][bit];
#endif
  }
  ~Observation()
  {
    flush();
#if !defined(TS_R61_WIRE) && !defined(TS_R61_ACTIVE) && !defined(TS_R62)
    for(int i=0;i<2;++i)for(int f=0;f<families;++f)for(int c=0;c<previousClasses;++c)
      for(int j=0;j<512;++j){const auto &v=counts[i][f][c][j];if(v[0]+v[1])
        std::fprintf(stderr,"R61_H %d %d %d %d %llu %llu\n",i,f,c,j,(unsigned long long)v[0],(unsigned long long)v[1]);}
#endif
  }
};
inline thread_local Observation observed;
struct Scope
{
  const TransformUnit &tu;CompID c;
  Scope(const TransformUnit &t,CompID component):tu(t),c(component){observed.enter(tu,c);}
  ~Scope(){observed.leave(tu,c);}
};
}
