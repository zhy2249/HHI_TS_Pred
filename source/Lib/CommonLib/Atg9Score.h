#pragma once
#include <algorithm>
#include <cstdint>
// Integer causal drift correction. Statistics are driven only by the parent probability.
namespace AtgScore16 {
struct Weight { int16_t local64,local512,all8,all512,dir64,dir512,pol512; };
struct BatchWeight { int16_t fast,mid,slow; };
#include "Atg9FilterWeights.inc"

template<int N> inline int shrink(int x){
  // Both signs rounded symmetrically. x and -x fit signed int throughout.
  return x<0 ? -((-x+(1<<(N-1)))>>N):((x+(1<<(N-1)))>>N);
}
inline int step(int total){return std::clamp(shrink<19>(total),-24,24);}
struct Pair {
  int mid=0,slow=0;
  void add(int e){mid+=e-shrink<6>(mid); slow+=e-shrink<9>(slow);}
};
struct Region{
  Pair local,sign[3];
  int pol=0;
};
struct Batch {
  int fast=0,mid=0,slow=0,sum=0;
  unsigned seen=0;int action=0;
  void add(int e,unsigned k){
    sum+=e;
    if((++seen&3u)!=0)return;
    fast+=sum-shrink<1>(fast);
    mid+=sum-shrink<4>(mid);
    slow+=sum-shrink<7>(slow);
    sum=0;
    const auto &w=batchWeights[k];
    action=step(w.fast*fast+w.mid*mid+w.slow*slow);
  }
};
struct State {
  Region group[20]{};
  Batch delayed[20]{};
  int allFast=0,allSlow=0;
  unsigned before=0;
  static bool batch(unsigned mode){return mode==43||mode>=46;}
  static unsigned index(int r,int q){return 1+(q>r)-(q<r);}
  int select(unsigned mode,unsigned g,unsigned k,int r,int q)const{
    if(batch(mode))return delayed[g].action;
    const auto&w=(mode==44?plainWeights:mainWeights)[k];
    const auto&a=group[g];
    const auto&d=a.sign[index(r,q)];
    return step(w.local64*a.local.mid+w.local512*a.local.slow+
                w.all8*allFast+w.all512*allSlow+w.dir64*d.mid+w.dir512*d.slow+
                (q>=256?w.pol512:-w.pol512)*a.pol);
  }
  void push(unsigned mode,unsigned g,unsigned k,int r,unsigned y){
    const int q=int(before),e=(int(y)<<10)-(2*q+1);
    if(batch(mode)){delayed[g].add(e,k);return;}
    auto &a=group[g];
    a.local.add(e);
    a.sign[index(r,q)].add(e);
    allFast+=e-shrink<3>(allFast);
    allSlow+=e-shrink<9>(allSlow);
    a.pol+=(q>=256?e:-e)-shrink<9>(a.pol);
  }
};
} // namespace AtgScore16
