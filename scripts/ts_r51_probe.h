#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include <array>
#include <cstdio>
#include <map>
namespace TsR51
{
struct Reference
{
  int kind=0; // 0 absent CBF, 1 earlier decoded, 2 signalled frontier, 3 no point information.
  int width=0,height=0,last=-1,id=-1;
  bool point=false,coded=false;
  const TCoeff *coeff=nullptr;
  std::vector<int> rank;
};
struct Research
{
  std::array<Reference,2> refs;
  std::map<std::array<unsigned,4>,std::array<uint64_t,2>> hist;
  std::map<std::array<int,2>,std::array<uint64_t,4>> pictures;
  std::array<unsigned,32> samples{};
  int n=0,coded=0,component=0,poc=-1;bool ts=false;
  void begin(const TransformUnit &tu,CompID c,bool skip)
  {
    poc=tu.cu->slice->m_poc;component=c;ts=skip;n=coded=0;
    if(tu.jointCbCr || tu.chromaFormat==ChromaFormat::_400)return;
    const auto &own=tu.blocks[c];const bool spatial=tu.mtsIdx[c]==MtsType::SKIP;
    for(unsigned i=0;i<tu.blocks.size();++i){
      auto o=CompID(i);const auto &area=tu.blocks[o];
      if(o==c || !area.valid() || own.lumaPos()!=area.lumaPos() || own.lumaSize()!=area.lumaSize())continue;
      CHECK(n>=2,"unexpected coextensive reference count");auto &r=refs[n++];
      r.width=area.width;r.height=area.height;r.id=i;r.coded=TU::getCbf(tu,o);coded+=r.coded;r.rank.clear();r.last=-1;r.coeff=nullptr;
      bool otherSpatial=tu.mtsIdx[o]==MtsType::SKIP;
      r.point=(!spatial && !otherSpatial) || (spatial && otherSpatial && own.width==area.width && own.height==area.height);
      if(!r.coded){r.kind=0;continue;}
      if(!r.point){r.kind=3;continue;}
      if(i<unsigned(c)){r.kind=1;r.coeff=tu.getCoeffs(o).buf;continue;}
      if(otherSpatial && !tu.cu->slice->m_tsResidualCodingDisabledFlag){r.kind=3;continue;}
      r.kind=2;r.last=tu.lastPos[o];
      CHECK(r.last<0 || r.last>=r.width*r.height,"missing signalled frontier");
      CoeffCodingContext geo(tu,o,false,tu.cu->getBdpcmMode(o));
      r.rank.assign(r.width*r.height,r.last+1);
      for(int j=0;j<=r.last;++j)r.rank[geo.blockPos(j)]=j;
    }
  }
  void verify(const TransformUnit &tu)
  {
    if(tu.jointCbCr)return;
    for(unsigned i=0;i<tu.blocks.size();++i){auto c=CompID(i);auto &area=tu.blocks[c];
      if(!area.valid() || !TU::getCbf(tu,c) || (tu.mtsIdx[c]==MtsType::SKIP && !tu.cu->slice->m_tsResidualCodingDisabledFlag))continue;
      CoeffCodingContext g(tu,c,false,tu.cu->getBdpcmMode(c));auto q=tu.getCoeffs(c);int last=tu.lastPos[c];
      CHECK(last<0 || last>=int(area.area()) || !q.buf[g.blockPos(last)],"signalled last has zero magnitude");
      for(int j=last+1;j<int(area.area());++j){
        // For zero-out transforms the grouped ROM can repeat padding beyond
        // the effective domain. Compare unique raster positions instead.
        if(j>=tu.getTbAreaAfterCoefZeroOut(c))break;
        CHECK(q.buf[g.blockPos(j)],"positive coefficient beyond received frontier");
      }
    }
  }
  template<class Decoder> unsigned read(Decoder &dec,unsigned id,const CoeffCodingContext &c,int scan,unsigned threshold)
  {
    int f=int(threshold)+2*(component!=0)+4*int(ts);auto &stat=pictures[{poc,f}];
    if(!n){++stat[3];return dec.decodeBin(id);}
    int x=c.posX(scan),y=c.posY(scan),zero=0,yes=0;
    std::array<int,2> type{-1,-1},value{-1,-1},last{-1,-1};
    for(int k=0;k<n;++k){
      const auto &r=refs[k];
      if(!r.point || x>=r.width || y>=r.height)continue;
      type[k]=r.kind;
      if(r.kind==0){++zero;continue;}
      if(r.kind==3)continue;
      int i=y*r.width+x;
      if(r.kind==1){
        const unsigned a=std::abs(int(r.coeff[i]));value[k]=a;if(a>threshold)++yes;else ++zero;
      }else{
        int j=r.rank[i];value[k]=j;last[k]=r.last;
        if(j>r.last)++zero;else if(j==r.last && !threshold)++yes;
      }
    }
    unsigned g=9*(3*(n-1)+coded)+3*yes+zero;
    const auto &p=static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];unsigned raw=p.state(),old[2]={p.estFracBits(0),p.estFracBits(1)};
    unsigned bit=dec.decodeBin(id);++hist[{unsigned(poc!=0),unsigned(f),g,raw>>6}][bit];
    ++stat[0];stat[1]+=bit;stat[2]+=old[bit];
    unsigned sample=unsigned(ts)+2*threshold+4*unsigned(coded>0)+8*unsigned(yes>0)+16*unsigned(component!=0);
    if(samples[sample]++<10)std::fprintf(stderr,"R51_V %d %d %u %d %d %d %d %d %d %d %d %d %u\n",
      n,coded,threshold,type[0],value[0],last[0],type[1],value[1],last[1],zero,yes,f,g);
    return bit;
  }
  ~Research(){
    for(const auto &e:hist){const auto &k=e.first;std::fprintf(stderr,"R51_H %u %u %u %u %llu %llu\n",k[0],k[1],k[2],k[3],(unsigned long long)e.second[0],(unsigned long long)e.second[1]);}
    for(const auto &e:pictures){const auto &k=e.first;const auto &v=e.second;std::fprintf(stderr,"R51_P %d %d %llu %llu %llu %llu\n",k[0],k[1],
      (unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2],(unsigned long long)v[3]);}
  }
};
inline thread_local Research observed;
}
