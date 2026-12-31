#pragma once
#include <algorithm>
#include <cstdint>
namespace e103{
struct Cell{
 int16_t b=0,w=0,sum=0,dot=0;
 uint8_t n=0;
 int updateScore(int d,int gain)const{
   return d+((32*int(b)+gain*int(w)*std::clamp(d,-24,24)+512)>>10);
 }
 void arrive(int x,int q,int y){
   if(n==7){
     b+=(2*int(sum)-b+128)>>8;w+=(2*int(dot)-w+128)>>8;
     sum=dot=0;n=0;
   }else{
     int e=1024*y-2*q-1;
     sum+=e;dot+=(x*e)>>4;++n;
   }
 }
};
inline bool live(int g){return g==5||g==10||g==11||g==12||g==13||g==17;}
}

