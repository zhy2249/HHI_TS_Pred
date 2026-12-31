#pragma once
#include <type_traits>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <stdexcept>
#include <immintrin.h>
#include "mapped24.hpp"
namespace step28 {
static inline int dot(__m128i x){
 x=_mm_add_epi32(x,_mm_srli_si128(x,8));x=_mm_add_epi32(x,_mm_srli_si128(x,4));
 return _mm_cvtsi128_si32(x);
}
inline unsigned row(int u,int score){
 int d=std::clamp((score+128)>>8,-96,96);
 if(!d)return u;
 auto r=mapped24::parts(u,d);
 return std::abs(d)<=48?(r.n<<9)/r.d:unsigned((uint64_t(r.n)<<9)/r.d);
}
template<int D,bool Tied>struct Record {
 static_assert(D==8||D==16);
 int8_t w[D],correction[8];uint8_t decay[Tied?1:2][D];
 int8_t bias[2][D],drive[Tied?1:2][D];
};
template<int K,int D,bool Tied>struct Table{
 static_assert(K<=256&&K>0);
 using Entry=Record<D,Tied>;
 uint8_t slot[1362];
 Entry items[K];
 inline const Entry& get(unsigned c)const{return items[slot[c]];}
 void load(const std::string&file,uint64_t check){
  static_assert(sizeof(Entry)==8+D*(Tied?5:7));
  static_assert(sizeof(Table)==1362+K*sizeof(Entry));
  std::ifstream in(file,std::ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw std::runtime_error("D6-28 file size mismatch");
  uint64_t key=0;for(size_t j=0;j<sizeof(*this);j++)key=key*65599+((const uint8_t*)this)[j];
  if(key!=check)throw std::runtime_error("D6-28 file mismatch");
  if constexpr(K<256)for(auto u:slot)if(u>=K)throw std::runtime_error("D6-28 bad index");
 }
};
template<int D,bool Tied>struct Chain {
 using Entry=Record<D,Tied>;
 using Vector=typename std::conditional_t<D==8,__m128i,__m256i>;
 Vector h;
 void reset(){std::memset(&h,0,sizeof h);}
 template<class T>static inline Vector unpack(const T*x){
  if constexpr(D==8){
   auto q=_mm_loadl_epi64((const __m128i*)x);
   if constexpr(std::is_signed_v<T>)return _mm_cvtepi8_epi16(q);
   else return _mm_cvtepu8_epi16(q);
  }else{
   auto q=_mm_loadu_si128((const __m128i*)x);
   if constexpr(std::is_signed_v<T>)return _mm256_cvtepi8_epi16(q);
   else return _mm256_cvtepu8_epi16(q);
  }
 }
 inline int inner(const Entry&r)const{
  if constexpr(D==8){
   auto z=_mm_srai_epi16(_mm_add_epi16(h,_mm_set1_epi16(4)),3);
   return dot(_mm_madd_epi16(z,unpack(r.w)));
  }else{
   auto z=_mm256_srai_epi16(_mm256_add_epi16(h,_mm256_set1_epi16(4)),3);
   auto p=_mm256_madd_epi16(z,unpack(r.w));
   return dot(_mm_add_epi32(_mm256_castsi256_si128(p),_mm256_extracti128_si256(p,1)));
  }
 }
 inline Vector precompute(const Entry&r,unsigned k,int s)const{
  auto a=unpack(r.decay[k]),v=unpack(r.drive[k]);
  if constexpr(D==8){
   auto old=_mm_mulhrs_epi16(h,_mm_slli_epi16(a,7));
   auto add=_mm_mulhrs_epi16(_mm_slli_epi16(v,5),_mm_set1_epi16(s*128));
   return _mm_add_epi16(old,add);
  }else{
   auto old=_mm256_mulhrs_epi16(h,_mm256_slli_epi16(a,7));
   auto add=_mm256_mulhrs_epi16(_mm256_slli_epi16(v,5),_mm256_set1_epi16(s*128));
   return _mm256_add_epi16(old,add);
  }
 }
 inline unsigned predict(const Entry&r,int raw,int s,int side,int quality,int w,int height,int depth){
  auto z=_mm_setr_epi16(64,s,side,(raw>>1)-128,quality-32,(w+height-8)*8,(w-height)*8,(depth-3)*16);
  int value=64*s+inner(r)+dot(_mm_madd_epi16(z,_mm_cvtepi8_epi16(_mm_loadl_epi64((const __m128i*)r.correction))));
  if constexpr(Tied)h=precompute(r,0,s);
  return row(raw,value);
 }
 inline void apply(const Entry&r,unsigned y,int s){
  auto b=unpack(r.bias[y]);
  if constexpr(!Tied)h=precompute(r,y,s);
  if constexpr(D==8){
   auto v=_mm_add_epi16(h,_mm_slli_epi16(b,4));
   h=_mm_max_epi16(_mm_set1_epi16(-12288),_mm_min_epi16(_mm_set1_epi16(12288),v));
  }else{
   auto v=_mm256_add_epi16(h,_mm256_slli_epi16(b,4));
   h=_mm256_max_epi16(_mm256_set1_epi16(-12288),_mm256_min_epi16(_mm256_set1_epi16(12288),v));
  }
 }
};
}
#ifdef ROWS28
namespace fwd28 {
 using Model=step28::Table<ROWS28,WIDTH28,LOCK28>;
 using Carry=step28::Chain<WIDTH28,LOCK28>;
}
#endif
