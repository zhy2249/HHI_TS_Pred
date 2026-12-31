#pragma once
#include "sse28.hpp"
#include <array>
namespace compact29{
template<int L,bool Decay>struct Params{
 alignas(16) int16_t k[L][8];
};
template<int L>struct Params<L,true>{
 alignas(16) int16_t k[L][8],a[L][8];
};
template<int L>struct Memory{
 __m128i d[L];
};
template<int L,int Shift,bool Decay>struct Forecaster {
 static_assert(Shift>=0&&Shift<=6&&(L==1||L==2));
 using Rates=Params<L,Decay>;using Vec=step28::Record<8,true>;
 struct alignas(16) Temporary{
  __m128i a[L],b[L],zero[L];
  void commit(Memory<L>&s,int y)const{
   auto all=_mm_set1_epi16(-y);
   for(int j=0;j<L;j++){
    auto step=_mm_add_epi16(zero[j],_mm_and_si128(all,b[j]));
    s.d[j]=_mm_adds_epi16(a[j],step);
   }
  }
 };
 step28::Chain<8,true> h;
 Memory<L>live[37];
 void reset(){h.reset();std::memset(live,0,sizeof live);}
 static inline __m128i blend(__m128i w,__m128i d){
  if constexpr(Shift==0)return _mm_add_epi16(w,_mm_mulhrs_epi16(d,_mm_set1_epi16(128)));
  return _mm_add_epi16(_mm_slli_epi16(w,Shift),_mm_mulhrs_epi16(d,_mm_set1_epi16(128<<Shift)));
 }
 inline int predict(Temporary&v,unsigned tag,const Rates&p,const Vec&r,int raw,int s,int side,int quality,int width,int height,int depth){
  auto x=_mm_setr_epi16(64,s,side,(raw>>1)-128,quality-32,(width+height-8)*8,(width-height)*8,(depth-3)*16);
  auto z=_mm_srai_epi16(_mm_add_epi16(h.h[0],_mm_set1_epi16(4)),3);
  auto&bank=live[tag];
  auto w=blend(h.read8(r.correction),bank.d[0]);
  auto wh=h.read8(r.w);
  if constexpr(L==2)wh=blend(wh,bank.d[1]);else if constexpr(Shift>0)wh=_mm_slli_epi16(wh,Shift);
  auto sum=_mm_add_epi32(_mm_madd_epi16(w,x),_mm_madd_epi16(wh,z));
  int score=step28::dot(sum);
  if constexpr(Shift>0)score=(score+(1<<(Shift-1)))>>Shift;
  h.h[0]=h.common(r,0,s,0);
  for(int j=0;j<L;j++){
   v.a[j]=bank.d[j];
   if constexpr(Decay)v.a[j]=_mm_mulhrs_epi16(v.a[j],_mm_load_si128((const __m128i*)p.a[j]));
   v.b[j]=_mm_mulhrs_epi16(_mm_slli_epi16(j?z:x,4),_mm_load_si128((const __m128i*)p.k[j]));
  }
  int row=step28::row(raw,64*s+score);
  auto corr=_mm_set1_epi16(-32*(2*row+1));
  for(int j=0;j<L;j++)v.zero[j]=_mm_mulhrs_epi16(v.b[j],corr);
  return row;
 }
 inline void commit(const Temporary&v,unsigned tag,const Vec&r,int y,int s){
  h.apply(r,y,s);v.commit(live[tag],y);
 }
};
}
