#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include <array>
#include <cstdio>
#include <fstream>
namespace TsR44
{
inline unsigned category(uint64_t mask,unsigned position)
{
  uint64_t remaining=mask>>position;
  return !remaining?0:1+unsigned(remaining&1);
}
struct Research
{
  using Pair=std::array<uint64_t,2>;
  std::array<Pair,2> axes{};
  std::array<std::array<std::array<std::array<Pair,512>,9>,8>,2> hist{};
  std::array<std::array<uint64_t,3>,8> picture{};
  std::array<unsigned,32> starts{};
  std::array<std::array<int,9>,8> table{};
  int poc=-1,component=0;
  bool ts=false,valid=false,record=false;
  Research()
  {
#ifdef TS_R44_WIRE
    const auto path=std::getenv("HHI_R44_TABLE");CHECK(!path,"missing frozen support table");
    std::ifstream in(path);int d;
    for(auto &f:table)for(auto &x:f){CHECK(!(in>>d)||std::abs(d)>64,"invalid support correction");x=d;}
    CHECK(in>>d,"long support table");
#endif
  }
  void flush()
  {
    for(int f=0;f<8;++f){auto &v=picture[f];if(v[0])std::fprintf(stderr,"R44_P %d %d %llu %llu %llu\n",poc,f,
        (unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2]);}
    picture={};
  }
  void begin(const TransformUnit &tu,CompID comp,const CoeffCodingContext &c,bool skip)
  {
    if(poc!=tu.cu->slice->m_poc){flush();poc=tu.cu->slice->m_poc;}
    component=int(comp);ts=skip;axes={};valid=c.width()<=64 && c.height()<=64;
    unsigned key=unsigned(ts)+2*(component!=0)+4*(c.width()>4)+8*(c.width()!=c.height())+16*(poc!=0);
    record=valid && starts[key]++<2;
    if(record)std::fprintf(stderr,"R44_V 0 %d %d %d %u %u\n",poc,component,ts,c.width(),c.height());
  }
  void mark(const CoeffCodingContext &c,int scan,unsigned a)
  {
    if(!valid || !a)return;
    const unsigned x=c.posX(scan),y=c.posY(scan);
    axes[0][0]|=uint64_t(1)<<x;axes[0][1]|=uint64_t(1)<<y;
    if(a>1){axes[1][0]|=uint64_t(1)<<x;axes[1][1]|=uint64_t(1)<<y;}
    if(record)std::fprintf(stderr,"R44_V 1 %u %u %u\n",x,y,a);
  }
  template<class Decoder> unsigned read(Decoder &dec,unsigned id,const CoeffCodingContext &c,int scan,unsigned kind)
  {
    if(!valid)return dec.decodeBin(id);
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];
    unsigned x=c.posX(scan),y=c.posY(scan),p=m.state(),j=p>>6;
    const unsigned cell=category(axes[kind][0],x)+3*category(axes[kind][1],y);
    const unsigned f=kind+2*(component!=0)+4*unsigned(ts);
    const int d=table[f][cell];
    const unsigned a=(64+std::max(d,0))*(2*j+1),b=(64+std::max(-d,0))*(1023-2*j);
    const unsigned next=(std::min(511u,512*a/(a+b))<<6)+(p&63);
#ifdef TS_R44_WIRE
    if(next!=p)TsWire::trace.offer(ts?4:8,id,p,next);
#endif
    const unsigned price0=m.estFracBits(0),price1=m.estFracBits(1);
    unsigned bit=dec.decodeBin(id);
#ifndef TS_R44_WIRE
    ++hist[poc!=0][f][cell][j][bit];
#endif
    auto &v=picture[f];++v[0];v[1]+=bit?price1:price0;v[2]+=next!=p;
    if(record)std::fprintf(stderr,"R44_V 2 %u %u %u %u %u %u %d %u %u\n",kind,x,y,cell,f,p,d,next,bit);
    return bit;
  }
  ~Research()
  {
    flush();
#ifndef TS_R44_WIRE
    for(int a=0;a<2;++a)for(int f=0;f<8;++f)for(int g=0;g<9;++g)for(int j=0;j<512;++j){
      auto &v=hist[a][f][g][j];if(v[0]+v[1])std::fprintf(stderr,"R44_H %d %d %d %d %llu %llu\n",a,f,g,j,
        (unsigned long long)v[0],(unsigned long long)v[1]);}
#endif
  }
};
inline thread_local Research observed;
}
