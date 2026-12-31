#pragma once
#include <algorithm>
#include <cstdlib>
namespace e104 {
// Piecewise chord on a folded probability axis. Mode 1 uses the central knot and
// mode 2 splits the outer chord once. At most one score-dependent product.
template<int Mode> inline int emit(int row,int score){
  const int d=std::clamp(score,-96,96);
  const int k=std::min(2*row+1,1023-2*row);
  const int x=std::abs(d);
  const int h=(row<256?1:-1)*(std::max(0,x-16)+std::max(0,x-48));
  int a=0,b=0,j=0;
  if constexpr (Mode==1) {
    if(k<256){a=48*d+12*h;j=k;}
    else{a=12*h-16*d;j=512-k;b=16384*d;}
  }else if constexpr (Mode==2||Mode==3){
    if(k<128){a=56*d+21*h;j=k;}
    else if(k<256){a=40*d+3*h;j=k-128;b=7168*d+2688*h;}
    else if(Mode==3&&k<384){a=24*d-9*h;j=k-256;b=12288*d+3072*h;}
    else if(Mode==3){a=15*h-8*d;j=512-k;b=16384*d;}
    else{a=12*h-16*d;j=512-k;b=16384*d;}
  }else if constexpr (Mode==4) {
    int v=std::min(256,k);
    j=v;a=std::clamp(d,-64,64)*64;
  }else if constexpr (Mode==5){
    if(k<256){j=k;a=48*d;}else{j=512-k;a=-16*d;b=16384*d;}
  }
  int z=a*j+b;
  return std::clamp(row+((z+4096-(d>0))>>13),0,511);
}
inline int choose(int m,int r,int d){
  switch(m){
  case 1:return emit<1>(r,d);
  case 2:return emit<2>(r,d);
  case 3:return emit<3>(r,d);
  case 4:return emit<4>(r,d);
  case 5:return emit<5>(r,d);
  default:return -1;
  }
}
}
