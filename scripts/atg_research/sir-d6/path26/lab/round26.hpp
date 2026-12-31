#pragma once
#include "schedule25.hpp"
namespace quant26{
struct Param{
 __m256i bits,up,scale,lo,hi;
 void train(const uint8_t*x,int b){
  alignas(32)int16_t m[16];
  for(int i=0;i<16;i++){assert(x[i]<=13&&x[i]+b<=16);m[i]=1<<x[i];}
  scale=_mm256_load_si256((const __m256i*)m);
  bits=_mm256_sub_epi16(_mm256_setzero_si256(),scale);
  up=_mm256_srli_epi16(scale,1);
  lo=_mm256_sll_epi16(bits,_mm_cvtsi32_si128(b-1));
  hi=_mm256_sub_epi16(_mm256_sub_epi16(_mm256_setzero_si256(),lo),scale);
 }
 __m256i cast(__m256i v)const{
  auto q=_mm256_and_si256(_mm256_adds_epi16(v,up),bits);
  return _mm256_min_epi16(_mm256_max_epi16(q,lo),hi);
 }
};
}
