#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include <array>
#include <cstdio>
#include <map>
namespace TsR50
{
constexpr unsigned scale=32768;
struct Corpus
{
  std::map<std::array<unsigned,5>,std::array<uint64_t,2>> prefixes;
  std::map<std::array<unsigned,4>,std::array<uint64_t,2>> events;
  std::map<std::array<int,2>,std::array<uint64_t,5>> pictures;
  int poc=-1;
  std::array<unsigned,24> samples{};
  ~Corpus(){
    for(const auto &kv:events){const auto &k=kv.first;const auto &v=kv.second;
      std::fprintf(stderr,"R50_E %u %u %u %u %llu %llu\n",k[0],k[1],k[2],k[3],(unsigned long long)v[0],(unsigned long long)v[1]);}
    for(const auto &kv:prefixes){const auto &k=kv.first;const auto &v=kv.second;
      std::fprintf(stderr,"R50_H %u %u %u %u %u %llu %llu\n",k[0],k[1],k[2],k[3],k[4],(unsigned long long)v[0],(unsigned long long)v[1]);}
    for(const auto &kv:pictures){const auto &k=kv.first;const auto &v=kv.second;
      std::fprintf(stderr,"R50_P %d %d %llu %llu %llu %llu %llu\n",k[0],k[1],(unsigned long long)v[0],
        (unsigned long long)v[1],(unsigned long long)v[2],(unsigned long long)v[3],(unsigned long long)v[4]);}
  }
};
inline thread_local Corpus corpus;
struct Tail
{
  struct Site{unsigned raw=0,id=0,state=0,mass=0;};
  std::array<Site,16> path{};
  unsigned n=0,used=0,f=0,length=0;
  bool hit=false,seen=false;
  void first(const CoeffCodingContext &c,const TCoeff *q,int start,int budget,unsigned state,uint64_t tab,const Ctx &ctx,unsigned amp)
  {
    if(seen)return;
    seen=true;
    const int left=start-c.minSubPos()+1;
    if(left<=0 || budget<left+MAX_REG_BINS-1)return;
    CHECK(left>16,"unexpected ordinary CG");
    n=left;length=floorLog2(n);f=6*int(c.compID()!=COMP_Y)+2*(c.isLast()?0:(c.isNotFirst()?1:2))+int(amp>1);
    auto virt=c;
    std::array<unsigned,16> ids{};std::array<BinProbModel_Std,16> copy;unsigned slots=0;
    for(unsigned j=0;j<n;++j){
      int i=start-int(j);CHECK(q[c.blockPos(i)]!=0,"future decoder coefficient was not empty");
      unsigned id=virt.sigCtxIdAbs(i,q,state);unsigned slot=0;
      while(slot<slots && ids[slot]!=id)++slot;
      if(slot==slots){ids[slots]=id;copy[slots]=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];++slots;}
      auto &m=copy[slot];path[j]={m.state(),id,state,0};m.update(0);state=unsigned((tab>>(state<<3))&15);
    }
    unsigned z=scale;
    for(int i=n-1;i>=0;--i){unsigned p=64*(path[i].raw>>6)+32;z=((scale-p)*z+scale/2)/scale;path[i].mass=z;}
  }
  template<class Dec> unsigned read(Dec &dec,unsigned id,unsigned state)
  {
    if(!n || hit)return dec.decodeBin(id);
    CHECK(used>=n,"read after empty suffix");
    const auto &s=path[used++];
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];
    CHECK(id!=s.id || state!=s.state || m.state()!=s.raw,"reached zero continuation differs from its predicted native state");
    const unsigned px[2]={m.estFracBits(0),m.estFracBits(1)},b=dec.decodeBin(id);hit=b;
    ++corpus.prefixes[{unsigned(corpus.poc!=0),f,length,s.raw>>6,s.mass}][b];
    auto &v=corpus.pictures[{corpus.poc,int(f)}];++v[0];v[1]+=px[b];return b;
  }
  ~Tail()
  {
    if(!n)return;
    if(!hit && used!=n){std::fputs("incomplete promised empty path\n",stderr);std::abort();}
    ++corpus.events[{unsigned(corpus.poc!=0),f,length,path[0].mass}][!hit];
    auto &v=corpus.pictures[{corpus.poc,int(f)}];++v[2];v[3]+=!hit;v[4]+=path[0].mass;
    unsigned key=unsigned(hit)+2*std::min(3u,length)+8*(f/2%3);
    if(corpus.samples[key]++<6){
      std::fprintf(stderr,"R50_V %u %u %u",n,used,unsigned(hit));
      for(unsigned j=0;j<n;++j)std::fprintf(stderr," %u %u %u %u",path[j].raw,path[j].id,path[j].state,path[j].mass);
      std::fputc('\n',stderr);
    }
  }
};
}
