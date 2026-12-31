#pragma once
#include <algorithm>
#include <cstdint>
#include <cassert>
#include <immintrin.h>
namespace quick28{
template<int N>struct State28{alignas(32) int16_t h[N]{};};
constexpr int lanes=16;
struct Trans {
 int16_t a[9][16];
 template<int ctrl>inline void advance(State28<16>&h,const int16_t*z)const{
  auto gate=_mm256_slli_epi16(_mm256_loadu_si256((const __m256i*)a[0]),7);
  auto prior=_mm256_mulhrs_epi16(gate,_mm256_load_si256((const __m256i*)h.h));
  auto t=_mm256_adds_epi16(prior,_mm256_loadu_si256((const __m256i*)a[1]));
  if constexpr(ctrl>=4){
   alignas(32)int16_t delta[16];
   for(int l=0;l<16;l++){
    int v=0;for(int j=1;j<8;j++)v+=z[j]*a[1+j][l];
    delta[l]=std::clamp((v+8)>>4,-16384,16383);
   }
   t=_mm256_adds_epi16(t,_mm256_load_si256((const __m256i*)delta));
  }
  t=_mm256_min_epi16(_mm256_max_epi16(t,_mm256_set1_epi16(-16384)),_mm256_set1_epi16(16383));
  _mm256_store_si256((__m256i*)h.h,t);
 }
};
struct Input{
 int16_t x[16]{};
 inline void set(int u,int sum,int side,int qual,int w,int h,int depth,int phase,int mode,int plane,int skip,int merge){
  x[0]=64;x[1]=sum;x[2]=side;x[3]=(u>>1)-128;x[4]=qual-32;
  x[5]=(w+h-8)*8;x[6]=(w-h)*8;x[7]=(depth-3)*16;
  x[8]=(x[3]*sum+64)>>7;x[9]=(x[3]*side+64)>>7;
  x[10]=std::abs(int(x[3]))-64;x[11]=std::abs(sum);
  x[12]=phase*4;x[13]=mode*16;x[14]=plane*24;x[15]=32*(std::min(skip,2)+3*std::min(merge,2));
 }
};
struct Design {
 alignas(32) int16_t z[32]{};
 inline void set(const State28<16>&h,const Input&v){
  const auto a=_mm256_load_si256((const __m256i*)h.h);
  _mm256_store_si256((__m256i*)z,_mm256_srai_epi16(_mm256_add_epi16(a,_mm256_set1_epi16(4)),3));
  _mm256_store_si256((__m256i*)(z+16),_mm256_loadu_si256((const __m256i*)v.x));
 }
};
}
