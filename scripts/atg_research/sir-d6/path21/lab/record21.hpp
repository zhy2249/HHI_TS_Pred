#pragma once
#include "look21.hpp"
#include "income21.hpp"
#include "tune21.hpp"
namespace share21{
using namespace update21;
struct Frame{
 int16_t feed[16],target[16];
 int16_t d[16];uint8_t shrink[16];
 int16_t r,u,q,z,drive,corr,k;
 uint8_t t,group,y,live;
 uint32_t at;
 void fill(const observation21::Wave&p,const Event&e,int row,int bit,int index,int amount){
  t=p.t;y=bit;group=p.word.group;q=row;at=index;r=p.word.r;u=e.role==37?512:e.u;
  z=e.role==37?0:amount;k=p.stage;drive=p.value9(bit);corr=p.correction;
  _mm256_storeu_si256((__m256i*)d,p.orientation);
  live=p.word.kind==1&&bit&&p.hist.part<7;
  if(!live){
   alignas(32)int16_t b[16];_mm256_store_si256((__m256i*)b,p.feed);
   int k0=keyRow(4,p.word,bit);
   for(int l=0;l<16;l++){
    int coef=nibble(p.net.code[k0],l)-5;
    int m=(int(nibble(p.net.drift[2*group+bit],l))-8)*13;
    feed[l]=clamp(int(b[l]),-6000,6000);
    target[l]=int16_t(((drive*m+4)>>3)-((feed[l]*coef+2)>>2));
   }
   int j=p.token&511;
   int g=(p.net.palette[j]>>(4*bit))&15;
   auto v=Instance<false>::get4(p.net.event[2*j+bit]);
   _mm_storeu_si128((__m128i*)shrink,_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)p.net.lut[g][1]),v));
  }
 }
};
}
