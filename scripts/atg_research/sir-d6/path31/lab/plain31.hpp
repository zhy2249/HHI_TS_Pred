#pragma once
#include "single31.hpp"
#include <cstring>
namespace plain31{
constexpr bool coeff(int c){return (c>=179&&c<711)||(c>=837&&c<1103);}
struct Local{
 uint8_t radius,activity,scan;
 static inline Local structure(int widthBits,int heightBits,int legal){
  return {uint8_t(std::clamp(widthBits+heightBits-2,0,15)),uint8_t((legal&63)>>2),uint8_t(0)};
 }
 static inline Local bin(int x,int y,int mag,int population,int step,int state){
  auto clip=[](int t){return uint8_t(std::clamp(t,0,15));};
  return {clip(x+y),clip(4*std::min(3,population)+std::min(3,(mag-population)>>1)),clip(4*((std::max(1,step)-1)>>2)+state)};
 }
};
template<int N>struct Carry{
 static_assert(N==1||N==2||N==4);
 static constexpr int size=N==1?8:N*16;
 int16_t w[9*size];
 uint8_t word,group,mis;
 struct Pending{int id[N],g,u,row;};
 void reset(){std::memset(this,0,sizeof(*this));group=9;}
 inline unsigned read(Pending&v,int c,int u,Local x)const{
  int g=single31::region(c),base=size*g;v.g=g;v.u=u;
  if constexpr(N==1)v.id[0]=base+(word&7);
  if constexpr(N>=2){
   v.id[0]=base+x.radius;v.id[1]=base+16+x.activity;
  }
  if constexpr(N==4){
   v.id[2]=base+32+x.scan;
   v.id[3]=base+48+(word&3)*4+2*int(group==g)+mis;
  }
  int d=0;for(int j:v.id)d+=w[j];
  d=std::clamp(d,-32768,32767);
  return v.row=single31::adjust(u,d,N==4?2:1);
 }
 inline void update(const Pending&v,int y){
  const int e=single31::floorShift(1024*y-2*v.row-1,N==4?3:2);
  for(int j:v.id){
   int d=w[j];w[j]=int16_t(std::clamp(d-single31::floorShift(d,9)+e,-32768,32767));
  }
  if constexpr(N==1||N==4)word=uint8_t(word*2+y);
  if constexpr(N==4){group=uint8_t(v.g);mis=uint8_t((v.u>>8)!=y);}
 }
};
}
