#pragma once
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <cassert>
#include <fstream>
#include <stdexcept>
#include <immintrin.h>
#include "mapped24.hpp"
namespace fwd28 {
inline int sum(__m128i x){
 x=_mm_add_epi32(x,_mm_srli_si128(x,8));x=_mm_add_epi32(x,_mm_srli_si128(x,4));return _mm_cvtsi128_si32(x);
}
inline unsigned interval(int u,int score){
 int d=std::clamp((score+128)>>8,-96,96);
 if(!d)return u;
 auto r=mapped24::parts(u,d);
 return std::abs(d)<=48?(r.n<<9)/r.d:unsigned((uint64_t(r.n)<<9)/r.d);
}
struct Form {
 int8_t read[16];
 int16_t base[4];
 struct Advance{uint8_t a[16];int8_t b[16];} next[2];
};
static_assert(sizeof(Form)==88);
struct Model {
 uint8_t offset[1362];Form m[384];
 inline const Form& get(unsigned c)const{return m[int(offset[c])+(c-168u<1035?0:128)];}
 void load(const std::string&file,uint64_t hash){
  std::ifstream in(file,std::ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw std::runtime_error("D6-28 array length");
  uint64_t key=0;for(size_t j=0;j<sizeof(*this);j++)key=key*65599+((const uint8_t*)this)[j];
  if(key!=hash)throw std::runtime_error("D6-28 model fingerprint");
 }
};
static_assert(sizeof(Model)==35154);
struct alignas(32) Carry{
 __m256i h;
 void reset(){h=_mm256_setzero_si256();}
 inline unsigned predict(const Form&b,unsigned u,int s,int side)const{
  auto z=_mm256_srai_epi16(_mm256_add_epi16(h,_mm256_set1_epi16(4)),3);
  auto m=_mm256_madd_epi16(z,_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)b.read)));
  auto a=_mm_add_epi32(_mm256_castsi256_si128(m),_mm256_extracti128_si256(m,1));
  auto g=_mm_setr_epi16(64,s,side,int(u>>1)-128,0,0,0,0);
  auto d=_mm_madd_epi16(g,_mm_loadl_epi64((const __m128i*)b.base));
  return interval(u,sum(_mm_add_epi32(a,d)));
 }
 inline void apply(const Form&b,unsigned y){
  auto&r=b.next[y];
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(_mm_loadu_si128((const __m128i*)r.a)),7);
  auto t=_mm256_slli_epi16(_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)r.b)),4);
  h=_mm256_adds_epi16(_mm256_mulhrs_epi16(a,h),t);
  h=_mm256_min_epi16(_mm256_max_epi16(h,_mm256_set1_epi16(-16384)),_mm256_set1_epi16(16383));
 }
};
}
