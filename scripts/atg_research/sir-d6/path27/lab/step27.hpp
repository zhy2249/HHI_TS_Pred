#pragma once
#include "ref27.hpp"
namespace dwell27 {
struct Step {
 int slot=-1,y=-1,context=-1,group=-1;
 float keep[16],anchor[16];
 inline void observe(const Reference&u,int symbol){
  assert(u.permitted(symbol));
  slot=u.token&511;y=symbol;context=u.word.id;group=u.word.group;
  const auto&n=u.net;
  int side=u.role==37?0:u.secondary,score=u.role==37?0:u.amount;
  int drive=clamp(addr14::rd(355*(score+4*u.stage),9),-128,128);
  int p=u.role==37?32:unit24::memory(u.raw,score);
  int row=group*2+y;
  auto code=_mm256_loadu_si256((const __m256i*)n.code[group]);
  auto k=_mm256_maddubs_epi16(_mm256_set1_epi16(int16_t(64+256*(64+64*y-p))),code);
  auto lim=_mm256_max_epi16(_mm256_set1_epi16(-6000),_mm256_min_epi16(_mm256_set1_epi16(6000),u.feed));
  auto v=_mm256_mulhrs_epi16(_mm256_slli_epi16(lim,2),_mm256_slli_epi16(k,2));
  int16_t subtract[16];memcpy(subtract,&v,32);
  int j=n.palette[slot]>>(4*y)&15;
  for(int l=0;l<16;l++){
   int key=nibble(n.event[slot*2+y],l);
   int a=n.lut[j][1][key],b=int8_t(n.lut[j][0][key]);
   auto tap=[&](int r){return int(nibble(n.matrix[r][row],l))-8;};
   int z=-subtract[l]+2*drive*tap(0)+((side*tap(1)+1)>>1)+64*tap(2);
   int t=clamp(z+8*b,-16128,16128);
   keep[l]=a/256.f;anchor[l]=(int(u.state.h[l])-t+8*b)/256.f;
  }
 }
 inline int check(const Reference&u,int l)const{
  int j=u.net.palette[slot]>>(4*y)&15;
  int k=nibble(u.net.event[slot*2+y],l),b=int8_t(u.net.lut[j][0][k]),a=u.net.lut[j][1][k];
  int d=int(anchor[l]*256)-8*b;
  return u.state.h[l]-d+((a*d+128)>>8);
 }
};
}
