#pragma once
#include <cstdint>
#include <cstring>
#include <immintrin.h>
namespace active29 {
struct alignas(16) Bank{
 __m128i value[2];
 void clear(){value[0]=value[1]=_mm_setzero_si128();}
};
struct alignas(16) Rate{int16_t decay[16],gain[16];};
struct Project{
 __m128i x[2],a[2],t[2];
 template<int side>inline int evaluate(const Bank&b,const Rate&p,__m128i u,__m128i h){
  x[0]=u;x[1]=h;auto sum=_mm_setzero_si128();
  for(int j=0;j<2;j++){
   if((side==1&&j==1)||(side==2&&j==0))continue;
   auto k=_mm_load_si128((const __m128i*)(p.gain+8*j)),rho=_mm_load_si128((const __m128i*)(p.decay+8*j));
   a[j]=_mm_mulhrs_epi16(b.value[j],rho);
   t[j]=_mm_mulhrs_epi16(_mm_slli_epi16(x[j],4),k);
   sum=_mm_add_epi32(sum,_mm_madd_epi16(b.value[j],x[j]));
  }
  sum=_mm_add_epi32(sum,_mm_srli_si128(sum,8));sum=_mm_add_epi32(sum,_mm_srli_si128(sum,4));
  return (_mm_cvtsi128_si32(sum)+128)>>8;
 }
 template<int side>inline void finish(Bank&b,int q,int y){
  auto v=_mm_set1_epi16(32*(1024*y-2*q-1));
  for(int j=0;j<2;j++){
   if((side==1&&j==1)||(side==2&&j==0))continue;
   b.value[j]=_mm_adds_epi16(a[j],_mm_mulhrs_epi16(t[j],v));
  }
 }
};
}
