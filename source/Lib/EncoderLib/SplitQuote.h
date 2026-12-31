#pragma once
#include "CommonLib/E104/Mode.h"
#include <cstdio>
#include <cmath>
namespace e104 {
inline uint64_t bill(uint64_t base,int64_t shift,int mode){
  if(mode<=1)return base;
  const int64_t sum=int64_t(base)+(mode==3?shift/2:shift);
  CHECK(sum<0,"Negative estimated split rate");
  return uint64_t(sum);
}
// Shadow statistics are over visited search nodes, never additive coding gains.
struct Audit {
  struct Bin {
    long long pairs=0,diff=0,flip=0,leaf2split=0,split2leaf=0;
    long long nodes=0,rerank=0,skipped=0,candidates=0,roots=0;
    double absPrice=0,local=0,root=0;
  } x[2];
  ~Audit(){
    for(int j=0;j<2;++j){
      auto &s=x[j];
      if(!s.candidates)continue;
      std::printf("E104Audit intra=%d candidates=%lld pairs=%lld diff=%lld flip=%lld leaf2split=%lld split2leaf=%lld nodes=%lld rerank=%lld skipped=%lld roots=%lld price=%.9f local=%.9f root=%.9f\n",
          j,s.candidates,s.pairs,s.diff,s.flip,s.leaf2split,s.split2leaf,s.nodes,s.rerank,s.skipped,s.roots,s.absPrice/32768,s.local/32768,s.root/32768);
    }
  }
};
inline Audit::Bin& audit(bool intra){ static thread_local Audit a;return a.x[intra]; }
struct Level {
  int64_t pending=0,best=0;
  bool split=false,wonSplit=false,seen=false,uncertain=false;
  double low=MAX_DOUBLE,win=MAX_DOUBLE;
  void set(int64_t price,bool branch){pending=price;split=branch;}
  void compare(double cost,double prior,bool take,bool intra){
    auto &s=audit(intra);
    ++s.candidates;
    if(seen && prior<MAX_DOUBLE){
      const double margin=cost-prior;
      const double delta=double(pending-best);
      const bool before=margin<0,after=margin+delta<0;
      if(before!=take){uncertain=true;}
      else{
        ++s.pairs;
        s.absPrice+=std::abs(delta);
        s.diff+=(delta!=0);
        if(before!=after){
          ++s.flip;
          const bool prev=before?split:wonSplit,next=after?split:wonSplit;
          s.leaf2split+=(!prev&&next);
          s.split2leaf+=(prev&&!next);
        }
      }
    }
    const double revised=cost+pending;
    low=std::min(low,revised);
    if(take){seen=true;win=revised;best=pending;wonSplit=split;}
  }
  void finish(bool intra,unsigned depth){
    auto &s=audit(intra);
    if(!seen||uncertain){++s.skipped;return;}
    ++s.nodes;
    const double g=win-low;
    if(g>0){++s.rerank;s.local+=g;}
    if(!depth){++s.roots;s.root+=g;}
  }
};
}
