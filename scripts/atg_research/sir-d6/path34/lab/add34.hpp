#pragma once
#include "key30.hpp"
#include <immintrin.h>
#include <type_traits>
namespace delta30 {
template<int Banks,int Bits>struct SumOrbit {
 static_assert((Banks>=4&&Banks<=8)&&(Bits==4||Bits==8));
 using Word=std::conditional_t<Bits==4,uint32_t,uint64_t>;
 Word term[Key::start(Banks)];
 template<int Method>inline __m128i read(const Key&k)const{
  if constexpr(Bits==8){
   auto result=_mm_setzero_si128();
   for(int j=0;j<Banks;j++){
    const uint64_t v=term[k.id(j)];
    result=_mm_add_epi16(result,_mm_cvtepi8_epi16(_mm_cvtsi64_si128(v)));
   }
   return _mm_slli_epi16(result,3);
  }else{
   uint64_t sum=0,l=0;
   #pragma GCC unroll 8
   for(int i=0;i<Banks;i++){
    auto v=term[k.id(i)];
    if constexpr(Method==0){
     sum+=v;l+=v&0x0f0f0f0fu;
    }else sum+=((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;
   }
   uint64_t joined=Method==0?l|((sum-l)<<28):sum;
   auto q=_mm_cvtepu8_epi16(_mm_cvtsi64_si128(joined));
   return _mm_slli_epi16(_mm_sub_epi16(q,_mm_set1_epi16(8*Banks)),6);
  }
 }
};
}
