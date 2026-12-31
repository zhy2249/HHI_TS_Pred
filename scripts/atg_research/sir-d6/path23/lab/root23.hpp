#pragma once
#include "cell23.hpp"
namespace root23{
using namespace joint23;
struct Selector{
 uint8_t source[16];
 uint8_t gain[16];
 int8_t center[16];
 template<int Var>inline __m256i mapping(__m128i a,__m128i b)const{
  const __m128i k=_mm_loadu_si128((const __m128i*)source);
  auto t=_mm_or_si128(_mm_shuffle_epi8(a,k),_mm_shuffle_epi8(b,_mm_xor_si128(k,_mm_set1_epi8(-128))));
  auto m=_mm_loadu_si128((const __m128i*)gain);
  if constexpr(Var)m=_mm_and_si128(m,_mm_set1_epi8(127));
  auto x=_mm256_cvtepi8_epi16(t);
  auto w=_mm256_cvtepu8_epi16(m);
  return _mm256_mulhrs_epi16(_mm256_slli_epi16(x,4),_mm256_slli_epi16(w,7));
 }
 template<int R,int Var>inline __m256i retention()const{
  constexpr auto slow=32768-4*R,fast=32768-256*R;
  if constexpr(!Var){
   return _mm256_inserti128_si256(_mm256_castsi128_si256(_mm_set1_epi16(fast)),_mm_set1_epi16(slow),1);
  }else{
   auto m=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)gain));
   return _mm256_blendv_epi8(_mm256_set1_epi16(fast),_mm256_set1_epi16(slow),_mm256_srai_epi16(m,15));
  }
 }
 inline __m256i base()const{return _mm256_slli_epi16(_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)center)),6);}
};
static_assert(sizeof(Selector)==48);
struct Actual{Selector rows[NG];int8_t bias[384];};
struct alignas(32) Memory{
 Line11 trace,queue;uint8_t phase;
};
template<int R,bool Var,bool Raw=false>struct Single{
 Actual cfg{};Line11 h[47]{},sum[47]{};uint8_t count[47]{};
 void reset(){memset(h,0,sizeof h);memset(sum,0,sizeof sum);memset(count,0,sizeof count);}
 inline int row(int t,int record,int fine,int id,__m128i a,__m128i b,int y){
  auto&r=cfg.rows[t];
  auto z=r.mapping<Var>(a,b);
  auto hist=h[t].load();
  auto read=_mm256_adds_epi16(r.base(),hist);
  int q=finish23(record,fine,sum23(z,read)+8192*int(cfg.bias[id]));
  auto err=message(z,Raw?record:q,y);
  if constexpr(R>1){
   err=_mm256_add_epi16(sum[t].load(),err);
   if(++count[t]<R){sum[t].set(err);return q;}
   count[t]=0;sum[t].set(_mm256_setzero_si256());
  }
  h[t].set(_mm256_adds_epi16(_mm256_mulhrs_epi16(hist,r.retention<R,Var>()),err));
  return q;
 }
};
}
