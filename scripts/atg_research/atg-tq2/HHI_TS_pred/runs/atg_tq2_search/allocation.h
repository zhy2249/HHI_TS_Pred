#pragma once
#include <cstdint>
#include <stdexcept>
#define CHECK(c,msg) do {if(c)throw std::runtime_error(msg);}while(0)
namespace tq2d {
inline int64_t floorRatio(int64_t v, int64_t q) { return v < 0 ? -((-v+q-1)/q) : v/q; }

struct Allocation {
  int count[3]{}, lower[3]{}, prior[3]{}, done[3]{};
  int64_t rem[3]{};
  void prepare(int gap) {
    // Classes 0, 1 and 2 correspond to the two DQ phases and the entry level.
    const int n = count[0]+count[1]+count[2];
    const int score[3]={0,5,-13};
    const int sum=5*count[1]-13*count[2];
    const int den=128*n;
    int left=-int((int64_t(7)*gap*n+64)/128);
    for(int i=0;i<3;i++){
      int64_t a=int64_t(gap)*(n*(score[i]-7)-sum);
      lower[i]=int(floorRatio(a,den));
      rem[i]=a-int64_t(lower[i])*den;
      left-=count[i]*lower[i];
    }
    CHECK(left<0 || left>n, "TQ2-D1 allocation");
    for(int i=0;i<3;i++){
      prior[i]=left;
      for(int k=0;k<3;k++)if(rem[k]>rem[i])prior[i]-=count[k];
    }
  }
  int take(int i) {
    int rank=0;
    for(int j=0;j<3;j++)if(rem[j]==rem[i])rank+=done[j];
    ++done[i];
    return lower[i]+int(rank<prior[i]);
  }
};

}
#undef CHECK
