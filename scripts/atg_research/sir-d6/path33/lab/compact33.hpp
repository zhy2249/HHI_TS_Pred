#pragma once
#include "key30.hpp"
#include <immintrin.h>
#include <type_traits>
#include <algorithm>
namespace local33{
template<int N,int Bits>struct Sum{
 static_assert((N==4||N==8)&&(Bits==8||Bits==4));
 using Word=std::conditional_t<Bits==4,uint32_t,uint64_t>;
 uint8_t legal[64];
 Word term[455+64*(N-4)];
 inline unsigned index(int i,int x)const{
  if(i==0)return x;
  if(i==1)return 128+std::min(x,112);
  if(i==2)return 327+x;
  if(i==3)return x<64?240+legal[x]:199+x;
  return 455+(i-4)*64+x;
 }
 template<int Method>inline __m128i read(const delta30::Key&k)const{
  if constexpr(Bits==8){
   __m128i w=_mm_setzero_si128();
   #pragma GCC unroll 8
   for(int j=0;j<N;j++){
    auto v=term[index(j,k.v[j])];w=_mm_add_epi16(w,_mm_cvtepi8_epi16(_mm_cvtsi64_si128(v)));
   }
   return _mm_slli_epi16(w,3);
  }else{
   uint64_t s=0,t=0;
   #pragma GCC unroll 8
   for(int j=0;j<N;j++){
    auto v=term[index(j,k.v[j])];
    if constexpr(Method==0){s+=v;t+=v&0x0f0f0f0fu;}
    else s+=((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;
   }
   auto q=_mm_cvtepu8_epi16(_mm_cvtsi64_si128(Method==0?t|((s-t)<<28):s));
   return _mm_slli_epi16(_mm_sub_epi16(q,_mm_set1_epi16(8*N)),6);
  }
 }
};
}
