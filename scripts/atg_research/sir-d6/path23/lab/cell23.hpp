#pragma once
#include "shared11.hpp"
namespace joint23 {
using namespace forecast11;
constexpr int NG=47,DF=384;
struct alignas(32) Cell{ Line11 fast,slow,queue,beta; };
template<int M>struct Parameters{
 int8_t theta[16];uint8_t k[M][16];
 uint16_t mask;
 inline __m256i fixed()const{
  return _mm256_slli_epi16(_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)theta)),6);
 }
 inline __m256i gain(int a)const{return _mm256_cvtepu8_epi16(_mm_loadu_si128((const __m128i*)k[a]));}
};
static_assert(sizeof(Parameters<2>)==50);
static inline int finish23(int q,int fine,int score){
 int v=up11(score,8)+fine;
 return project11(q,clamp(v,-4096,4096));
}
static inline int sum23(__m256i z,__m256i b){
 auto p=_mm256_madd_epi16(z,b);
 auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
 a=_mm_add_epi32(a,_mm_srli_si128(a,8));
 return _mm_cvtsi128_si32(_mm_add_epi32(a,_mm_srli_si128(a,4)));
}
static inline __m256i message(__m256i f,int p,int y){
 int d=1024*y-(p==512?512:2*p+1);
 return _mm256_mulhrs_epi16(_mm256_slli_epi16(f,2),_mm256_set1_epi16(int16_t(32*d)));
}
template<int M=2,int R=4,int Type=0>
inline void advance(Cell&s,uint8_t&phase,const Parameters<M>&p,__m256i z){
 auto t=R==1?z:_mm256_add_epi16(s.queue.load(),z);
 if constexpr(R>1){
  if(++phase<R){s.queue.set(t);return;}
  phase=0;s.queue.set(_mm256_setzero_si256());
 }
 constexpr int r0=Type==0?1024:Type==1?128:Type==2?512:2048;
 constexpr int r1=Type==2?8:Type==3?32:16;
 auto dec=[](__m256i a,int r){return _mm256_sub_epi16(a,_mm256_mulhrs_epi16(a,_mm256_set1_epi16(int16_t(r))));};
 auto a=_mm256_adds_epi16(dec(s.fast.load(),r0*R/4),t);
 s.fast.set(a);
 auto g=_mm256_slli_epi16(p.gain(0),2);
 auto b=_mm256_setzero_si256(),h=b;
 if constexpr(M==2){
  b=_mm256_adds_epi16(dec(s.slow.load(),r1*R/4),t);
  s.slow.set(b);h=p.gain(1);
 }
 auto madd=[](__m256i x,__m256i w){
  return _mm256_srai_epi32(_mm256_add_epi32(_mm256_madd_epi16(x,w),_mm256_set1_epi32(16)),5);
 };
 auto lo=madd(_mm256_unpacklo_epi16(a,b),_mm256_unpacklo_epi16(g,h));
 auto hi=madd(_mm256_unpackhi_epi16(a,b),_mm256_unpackhi_epi16(g,h));
 s.beta.set(_mm256_adds_epi16(p.fixed(),_mm256_packs_epi32(lo,hi)));
}
struct Config {
 Parameters<2> par[NG];
 int8_t off[DF];
};
static_assert(sizeof(Config)==2734);
template<int R,int Type> struct Run{
 Config cfg{};
 Cell x[NG]{};uint8_t count[NG]{};
 void reset(){memset(x,0,sizeof x);memset(count,0,sizeof count);for(int i=0;i<NG;i++)x[i].beta.set(cfg.par[i].fixed());}
 inline int row(int t,int record,int fine,int id,__m256i v,__m256i hidden,int y){
  auto&p=cfg.par[t];
  auto a=Learner11<1,2>::choose(v,hidden,p.mask);
  int q=finish23(record,fine,sum23(a,x[t].beta.load())+8192*int(cfg.off[id]));
  advance<2,R,Type>(x[t],count[t],p,message(a,q,y));
  return q;
 }
};
}
