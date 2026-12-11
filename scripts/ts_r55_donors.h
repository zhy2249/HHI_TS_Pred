#pragma once
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsTerminalSign.h"
#include <array>
#include <cstdio>
#include <map>
namespace TsR55
{
struct Census
{
  std::map<std::array<int,5>,std::array<uint64_t,5>> rows;
  std::array<unsigned,24> witnesses{};
  template<class Positions,class Event> void note(const TransformUnit &tu,CompID c,const Positions &pos,
      const std::vector<size_t> &indices,const std::vector<Event> &events)
  {
    const int mode=tu.cu->slice->m_depQuantEnabledIdc,last=tu.lastPos[c];
    if(!mode || tu.jointCbCr || tu.cu->slice->m_signDataHidingEnabledFlag || last<=0)return;
    auto q=tu.getCoeffs(c);if(!q.at(0,0))return;
    CoeffCodingContext g(tu,c,false,tu.cu->getBdpcmMode(c));int d=mode==1?2:4;
    const int limit=std::min(last-1,(1<<g.log2CGSize())-1);
    const auto sarea=TU::getSignPredArea(tu,c);int rank=0;
    for(unsigned y=0;y<sarea.height;++y)for(unsigned x=0;x<sarea.width;++x)
      rank+=(x||y) && std::abs(int(q.at(x,y)))>=std::abs(int(q.at(0,0)));
    const bool pred=unsigned(rank)<pos.size();unsigned cost=32768;
    if(pred){CHECK(pos[rank].x || pos[rank].y,"wrong DC position");auto &e=events[indices[rank]];cost=e.native.estFracBits(e.bin);}
    const auto table=g_stateTransTab[mode];unsigned st=0,syndrome=0;uint64_t signature=14695981039346656037ULL;
    std::array<unsigned,16> before{};
    for(int i=last;i>=0;--i){
      if(i<16)before[i]=st;
      unsigned v=std::abs(int(q.buf[g.blockPos(i)]))&1u;
      if(i>=1 && i<=limit && ((i/d)&1))syndrome^=v;
      st=(table>>(8*st+4*v))&15;
    }
    for(int i=0;i<=last;++i)signature=TsTerminalSign::mix(signature,q.buf[g.blockPos(i)]);
    unsigned donors=0;bool exception=syndrome!=unsigned(q.at(0,0)<0);
    for(int i=1;i+d<=limit;++i){
      const int a=q.buf[g.blockPos(i)],b=q.buf[g.blockPos(i+d)];if(std::abs(a-b)!=1)continue;
      const bool ai=g.posX(i)<sarea.width && g.posY(i)<sarea.height;
      const bool bi=g.posX(i+d)<sarea.width && g.posY(i+d)<sarea.height;
      if(ai!=bi)continue;
      unsigned real=before[i+d],alt=real;
      for(int j=i+d;j>=i;--j){
        unsigned v=std::abs(int(q.buf[g.blockPos(j)]))&1u,changed=v^unsigned(j==i || j==i+d);
        real=(table>>(8*real+4*v))&15;alt=(table>>(8*alt+4*changed))&15;
      }
      CHECK(real!=alt || real!=before[i-1] || (((i/d)&1)==(((i+d)/d)&1)),"native pair did not preserve outgoing DQ state");
      donors|=1u<<i;
    }
    const auto a=tu.blocks[c];uint64_t key=14695981039346656037ULL;
    for(int k:{tu.cu->slice->m_poc,int(c),a.x,a.y,int(a.width),int(a.height),int(tu.cu->qp)})key=TsTerminalSign::mix(key,k);
    key=(key^(key>>30))*UINT64_C(0xbf58476d1ce4e5b9);key=(key^(key>>27))*UINT64_C(0x94d049bb133111eb);key^=key>>31;
    int count=0;for(unsigned m=donors;m;m>>=1)count+=m&1;
    auto &v=rows[{tu.cu->slice->m_poc,int(c),mode,int(pred),int(exception)}];
    ++v[0];v[1]+=bool(donors);v[2]+=count;v[3]+=donors?cost:0;v[4]+=cost;
    unsigned cls=int(pred)+2*int(exception)+4*unsigned(mode==2)+8*unsigned(std::min(count,2));
    if(witnesses[cls]++<5){
      std::fprintf(stderr,"R55_V %d %d %d %u %u",mode,last,limit,syndrome,donors);
      for(int i=0;i<=limit;++i)std::fprintf(stderr," %d %u",int(q.buf[g.blockPos(i)]),before[i]);
      std::fputc('\n',stderr);
    }
    if(donors && !(key&7)){
      std::fprintf(stderr,"R55_C %d %d %d %d %u %u %u %d %d %d %u %llu %d",tu.cu->slice->m_poc,int(c),a.x,a.y,a.width,
        a.height,st,mode,int(exception),rank,donors,(unsigned long long)signature,last);
      for(int i=1;i+d<=limit;++i)if((donors>>i)&1){int p=g.blockPos(i),r=g.blockPos(i+d);
        std::fprintf(stderr," %d %d %d %d %d",i,p,int(q.buf[p]),r,int(q.buf[r]));}
      std::fputc('\n',stderr);
    }
  }
  ~Census(){for(const auto &kv:rows){std::fprintf(stderr,"R55_P");for(int k:kv.first)std::fprintf(stderr," %d",k);
    for(auto v:kv.second){std::fprintf(stderr," %llu",(unsigned long long)v);}
    std::fputc('\n',stderr);}}
};
inline thread_local Census observed;
}
