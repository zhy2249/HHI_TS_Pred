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
 __m128i h[D/8];
 void reset(){for(auto&v:h)v=_mm_setzero_si128();}
 static inline __m128i read8(const int8_t*x){return _mm_cvtepi8_epi16(_mm_loadl_epi64((const __m128i*)x));}
 inline __m128i common(const Entry&r,unsigned k,int s,int i)const{
  auto a=_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)(r.decay[k]+i*8)));
  auto x=_mm_mulhrs_epi16(h[i],_mm_slli_epi16(a,7));
  auto t=read8(r.drive[k]+i*8);
  return _mm_add_epi16(x,_mm_mulhrs_epi16(_mm_slli_epi16(t,5),_mm_set1_epi16(s*128)));
 }
 inline unsigned predict(const Entry&r,int raw,int s,int side,int quality,int w,int height,int depth){
  auto x=_mm_setr_epi16(64,s,side,(raw>>1)-128,quality-32,(w+height-8)*8,(w-height)*8,(depth-3)*16);
  auto sum=_mm_madd_epi16(x,read8(r.correction));
  for(int j=0;j<D/8;j++){
   auto z=_mm_srai_epi16(_mm_add_epi16(h[j],_mm_set1_epi16(4)),3);
   sum=_mm_add_epi32(sum,_mm_madd_epi16(z,read8(r.w+8*j)));
   if constexpr(Tied)h[j]=common(r,0,s,j);
  }
  return row(raw,64*s+dot(sum));
 }
 inline void apply(const Entry&r,unsigned y,int s){
  for(int j=0;j<D/8;j++){
   if constexpr(!Tied)h[j]=common(r,y,s,j);
   auto t=_mm_add_epi16(h[j],_mm_slli_epi16(read8(r.bias[y]+8*j),4));
   h[j]=_mm_max_epi16(_mm_set1_epi16(-12288),_mm_min_epi16(_mm_set1_epi16(12288),t));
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
