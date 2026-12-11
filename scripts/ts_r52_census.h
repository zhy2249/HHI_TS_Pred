#pragma once
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsTerminalSign.h"
#include <array>
#include <cstdio>
#include <map>
namespace TsR52Census
{
struct Research
{
  std::map<std::array<int,5>,std::array<uint64_t,5>> rows;
  std::array<unsigned,16> samples{};
  template<class Positions,class Event> void observe(const TransformUnit &tu,CompID c,const Positions &pos,const std::vector<size_t> &indices,
                            const std::vector<Event> &events)
  {
    const int mode=tu.cu->slice->m_depQuantEnabledIdc;
    if(!mode || tu.jointCbCr || tu.cu->slice->m_signDataHidingEnabledFlag)return;
    const auto q=tu.getCoeffs(c);const int last=tu.lastPos[c];
    const int amp=std::abs(int(q.at(0,0)));if(!amp || last<=0)return;
    CoeffCodingContext g(tu,c,false,tu.cu->getBdpcmMode(c));
    unsigned state=0;auto tab=g_stateTransTab[mode];
    for(int i=last;i>=0;--i){unsigned parity=std::abs(int(q.buf[g.blockPos(i)]))&1u;state=(tab>>(8*state+4*parity))&15;}
    const auto region=TU::getSignPredArea(tu,c);
    unsigned rank=0;for(unsigned y=0;y<region.height;++y)for(unsigned x=0;x<region.width;++x)
      if((x||y) && std::abs(int(q.at(x,y)))>=amp)++rank;
    CHECK(rank>=(tu.numPredAreaSigns[c]&65535u),"DC rank outside actual sign list");
    const unsigned bit=TsTerminalSign::signBit(mode,state),negative=q.at(0,0)<0;
    const bool predicted=rank<pos.size();unsigned price=32768;
    if(predicted)
    {
      CHECK(pos[rank].x || pos[rank].y,"DC rank did not select DC");
      const auto &ev=events[indices[rank]];price=ev.native.estFracBits(ev.bin);
    }else CHECK(tu.getSignsPredArea(c)[rank]!=negative,"DC bypass sign differs");
    auto &v=rows[{tu.cu->slice->m_poc,int(c),mode,int(predicted),int(negative==bit)}];
    ++v[0];v[1]+=price;v[2]+=amp;v[3]+=unsigned(last);v[4]+=rank;
    unsigned key=int(predicted)+2*unsigned(negative)+4*(mode==2)+8*(bit!=negative);
    if(samples[key]++<10){
      std::fprintf(stderr,"R52_V %d %u %u %u %d %u %u %u %d",mode,state,bit,negative,amp,rank,unsigned(pos.size()),price,last+1);
      for(int i=last;i>=0;--i)std::fprintf(stderr," %d",std::abs(int(q.buf[g.blockPos(i)])));
      std::fputc('\n',stderr);
    }
  }
  ~Research(){for(const auto &it:rows){const auto &k=it.first;const auto &v=it.second;
    std::fprintf(stderr,"R52_P %d %d %d %d %d %llu %llu %llu %llu %llu\n",k[0],k[1],k[2],k[3],k[4],
      (unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2],(unsigned long long)v[3],(unsigned long long)v[4]);}}
};
inline thread_local Research observed;
}
