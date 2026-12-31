#pragma once
#include "basis102.h"
namespace e102 {
struct Moment{
 int16_t b=0,w=0,sum=0,dot=0;
 uint8_t n=0;
 inline int restore(int d) const{
    return d+floor2(32*int(b)+int(w)*std::clamp(d,-24,24)+512,10);
 }
 inline void observe(int z,int q,int y){
    if(n==15){
        b+=floor2(sum-int(b)+128,8);w+=floor2(dot-int(w)+128,8);
        sum=dot=0;n=0;
    }else{
        int e=1024*y-2*q-1;
        sum+=e;dot+=floor2(z*e,4);++n;
    }
 }
};
static_assert(sizeof(Moment)==10);
constexpr bool active(unsigned g,unsigned mode){
  if(mode==0)return false;
  if(mode==2)return g==5||g==10||g==11||g==12||g==13||g==17;
  if(mode==3)return g==10||g==12||g==13;
  if(mode==4)return g!=12&&g!=13;
  return true;
}
}


