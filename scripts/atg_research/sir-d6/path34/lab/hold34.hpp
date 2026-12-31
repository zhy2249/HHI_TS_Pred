#pragma once
#include "wire30.hpp"
namespace guard34{
using Reader=united30::Reader<4,4,0>;
struct Policy{int kind=0,frac=0,path=0,keep=0;};
static inline int group(int k,int id,int g,int r,int stage,int comp,int depth,int dq,int bs,int u){
 int coeff=(r==31||(r>=13&&r<=16));
 switch(k){
 case 0:return 0;
 case 1:return coeff;
 case 2:return g;
 case 3:return r;
 case 4:return id;
 case 5:return coeff?3:r<=3?0:r>=10&&r<=12?2:1;
 case 6:return coeff?4+dq:stage;
 case 7:return std::min(7,depth);
 case 8:return std::min(3,comp);
 case 9:return stage;
 case 10:return coeff?0:std::min(7,bs/2);
 case 11:return u>>6;
 }
 std::abort();
}
static inline __m128i bound(__m128i a){
 return _mm_max_epi16(_mm_set1_epi16(-12288),_mm_min_epi16(a,_mm_set1_epi16(12288)));
}
struct Memory{
 __m128i g{},side[160]{};
 int clips=0,capped=0;unsigned moves=0;
 inline void clear(){memset(side,0,sizeof side);g=_mm_setzero_si128();}
 inline __m128i read(int i){
  auto a=_mm_adds_epi16(g,side[i]);auto x=bound(a);clips+=_mm_movemask_epi8(_mm_cmpeq_epi16(x,a))!=65535;return x;
 }
 inline void post(int i,Policy q,__m128i u,__m128i t,int y,int row,int raw,const Reader::Vec&v){
  auto d=_mm_sub_epi16(t,u);
  if(q.path==1||q.path==2){
   auto get=[](const int8_t*q){return step28::Chain<8,true>::read8(q);};
   auto dif=_mm_slli_epi16(_mm_sub_epi16(get(v.bias[1]),get(v.bias[0])),4);
   int p=q.path==1?row:raw;
   d=_mm_mulhrs_epi16(dif,_mm_set1_epi16(32*(1024*y-2*p-1)));
  }
  if(q.path==3)d=t;
  auto carry=_mm_mulhrs_epi16(side[i],_mm_set1_epi16(q.keep*128));
  auto cut=_mm_mulhrs_epi16(d,_mm_set1_epi16(128*q.frac));
  auto sum=_mm_adds_epi16(carry,cut);
  auto a=bound(sum);capped+=_mm_movemask_epi8(_mm_cmpeq_epi16(a,sum))!=65535;
  side[i]=a;g=_mm_sub_epi16(t,a);moves++;
 }
};
}
