#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Quant.h"
#include "CommonLib/UnitTools.h"
#include <array>
#include <cstdio>
#include <fstream>
namespace TsR45
{
inline unsigned cell(unsigned amp,unsigned rest,unsigned x,unsigned y)
{
  unsigned band=std::min(4,floorLog2(amp));
  unsigned rival=!rest?0:(amp>rest?1:(amp==rest?2:3));
  return unsigned(x==0)+2*unsigned(y==0)+4*(rival+4*band);
}
inline unsigned adjusted(unsigned raw,int h)
{
  const unsigned p=2*(raw>>6)+1, n=p*(256+h),den=n+(1024-p)*(256-h);
  const unsigned q=std::clamp(unsigned((uint64_t(32768)*n+den/2)/den),1u,32767u);
  return (q>>6)==(raw>>6)?raw:q;
}
struct Entry { unsigned amp=0,x=0,y=0; };
struct Research
{
  using Pair=std::array<uint64_t,2>;
  std::array<std::array<std::array<std::array<Pair,512>,80>,4>,2> hist{};
  std::array<std::array<uint64_t,4>,4> picture{};
  std::array<std::array<int,80>,4> table{};
  std::array<unsigned,32> sampled{};
  std::array<Entry,SIGN_PRED_MAX_NUM> order{};
  std::array<unsigned,SIGN_PRED_MAX_NUM> classes{};
  Quant original{nullptr};
  std::vector<Position> oracle;
  unsigned n=0,family=0;
  int poc=-1;
  bool valid=false,record=false;
  Research()
  {
#ifdef TS_R45_WIRE
    const auto path=std::getenv("HHI_R45_TABLE");CHECK(!path,"missing frozen sign-amplitude table");
    std::ifstream in(path);int v;for(auto &f:table)for(auto &h:f){CHECK(!(in>>v)||std::abs(v)>255,"bad sign table");h=v;}
    CHECK(in>>v,"long sign-amplitude table");
#endif
  }
  void flush()
  {
    for(unsigned f=0;f<4;++f){auto &v=picture[f];if(v[0])
      std::fprintf(stderr,"R45_P %d %u %llu %llu %llu %llu\n",poc,f,(unsigned long long)v[0],
        (unsigned long long)v[1],(unsigned long long)v[2],(unsigned long long)v[3]);}
    picture={};
  }
  void begin(const TransformUnit &tu,CompID c,unsigned count,unsigned gt)
  {
    if(tu.cu->slice->m_poc!=poc){flush();poc=tu.cu->slice->m_poc;}
    valid=!tu.cs->sps->m_signDataHidingEnabledFlag && count>0;
    if(!valid)return;
    family=int(c!=COMP_Y)*2+unsigned(CU::isIntra(*tu.cu));
    n=0;const auto area=TU::getSignPredArea(tu,c);
    const auto width=gp_sizeIdxInfo->idxFrom(area.width),height=gp_sizeIdxInfo->idxFrom(area.height);
    const auto scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][width][height];
    const auto buf=tu.getCoeffs(c);
    CHECK(count>SIGN_PRED_MAX_NUM || !area.width || !area.height,"unsupported predicted sign count");
    unsigned key=family+4*(count>1)+8*(count>2)+16*(poc!=0);
    record=sampled[key]++<4;
    if(record)std::fprintf(stderr,"R45_V 0 %u %u %u %u\n",family,count,area.width,area.height);
    for(int i=int(area.area())-1;i>=0;--i)
    {
      unsigned x=scan[i].x,y=scan[i].y,a=std::abs(int(buf.at(x,y)));
      if(!a)continue;
      if(record)std::fprintf(stderr,"R45_V 1 %u %u %u %d\n",a,x,y,i);
      unsigned slot=n;
      while(slot && order[slot-1].amp<a)--slot;
      if(slot>=count)continue;
      if(n<count)++n;
      for(unsigned k=n-1;k>slot;--k)order[k]=order[k-1];
      order[slot]={a,x,y};
    }
    CHECK(n!=count,"local top amplitude count differs");
    original.getSignPosPredArea(tu,c,oracle);
    CHECK(oracle.size()<n,"native sign positions incomplete");
    unsigned sum=0,large=0;
    for(int i=int(n)-1;i>=0;--i){
      const auto &v=order[i];
      CHECK(v.x!=oracle[i].x || v.y!=oracle[i].y,"local descending sign order differs from native");
      classes[i]=cell(v.amp,sum,v.x,v.y);sum+=v.amp;large+=v.amp>1;
    }
    CHECK(large!=gt,"native gt1 sign context differs");
  }
  template<class Dec> unsigned read(Dec &dec,unsigned id,unsigned k)
  {
    if(!valid)return dec.decodeBin(id);
    CHECK(k>=n,"sign rank out of range");
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];
    unsigned g=classes[k],raw=m.state();int h=table[family][g];
    unsigned q=adjusted(raw,h),p0=m.estFracBits(0),p1=m.estFracBits(1);
#ifdef TS_R45_WIRE
    if(q!=raw)TsWire::trace.offer(family<2?4:8,id,raw,q);
#endif
    unsigned bit=dec.decodeBin(id);
#ifndef TS_R45_WIRE
    ++hist[poc!=0][family][g][raw>>6][bit];
#endif
    auto &v=picture[family];++v[0];v[1]+=bit;v[2]+=bit?p1:p0;v[3]+=q!=raw;
    if(record)std::fprintf(stderr,"R45_V 2 %u %u %u %u %d %u %u\n",k,g,family,raw,h,q,bit);
    return bit;
  }
  ~Research()
  {
    flush();
#ifndef TS_R45_WIRE
    for(unsigned a=0;a<2;++a)for(unsigned f=0;f<4;++f)for(unsigned g=0;g<80;++g)for(unsigned j=0;j<512;++j){
      auto &v=hist[a][f][g][j];if(v[0]+v[1])std::fprintf(stderr,"R45_H %u %u %u %u %llu %llu\n",a,f,g,j,
        (unsigned long long)v[0],(unsigned long long)v[1]);}
#endif
  }
};
inline thread_local Research observed;
}
