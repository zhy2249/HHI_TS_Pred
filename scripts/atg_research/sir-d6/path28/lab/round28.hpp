#pragma once
#include "affine28.hpp"
#include "unit24.hpp"
#include "shared11.hpp"
namespace quick28{
struct Quantized{
 int16_t w[24];
 struct Post{int16_t a[16],b[16],k[16];} out[2];
 inline int predict(const State28<16>&h,const Input&x,int u,int wide,bool coarse)const{
  Design d;d.set(h,x);int score=0;
  #pragma omp simd reduction(+:score)
  for(int j=0;j<24;j++)score+=int(w[j])*d.z[j];
  score=std::clamp((wide?(score+2)>>2:score)+64*x.x[1],-96*256,96*256);
  int n=(score+128)>>8;
  auto row=unit24::interval(u,n);
  return coarse?row:forecast11::project11(row,score-n*256);
 }
 inline void commit(State28<16>&h,int y,int drive,const Input&x)const{
  const auto&u=out[y];
  int fact=drive==1?x.x[1]:drive==2?x.x[3]:drive==3?x.x[1]+x.x[2]:drive==4?x.x[4]:0;
  int shift=drive==1?3:drive==4?2:4;
  for(int j=0;j<16;j++){
   int t=((u.a[j]*h.h[j]+128)>>8)+u.b[j]+((u.k[j]*fact+(1<<(shift-1)))>>shift);
   h.h[j]=std::clamp(t,-12288,12288);
  }
 }
};
static_assert(sizeof(Quantized)==240);
}
