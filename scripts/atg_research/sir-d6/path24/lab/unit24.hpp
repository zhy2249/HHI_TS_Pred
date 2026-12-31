#pragma once
#include "mapped24.hpp"
namespace unit24 {
using namespace std;
inline unsigned interval(int u,int d){
 if(d==0)return u;
 if(u==512){
  auto x=mapped24::parts(256,abs(d));
  unsigned q=(x.n<<9)/x.d;
  return d<0?511-q:q;
 }
 auto x=mapped24::parts(u,d);
 if(abs(d)<=48)return (x.n<<9)/x.d;
 return unsigned((uint64_t(x.n)<<9)/x.d);
}
inline int memory(int u,int amount){
 int d=(amount+194)/4-48;
 int p=2*u+1;
 int64_t v=int64_t(d*355)*p*(1024-p);
 return clamp(int(((int64_t(u+4)<<24)+v+(1<<23)-(d<0))>>27),0,64);
}
struct Path {
 int16_t coef[8]{},threshold[8]{};
 inline int derive(const Event&e,const Side&s,bool start)const{
  const auto*t=s.val;
  int x=t[2]+t[3],y=t[4]+t[5],a=max(0,int(t[14])-int(t[15]));
  auto b=_mm_setr_epi16(start,(e.extra.quality&31)-14,len(x),len(a),len(t[10]),int(len(y+1))-int(len(x+1)),a==0,t[7]&1);
  auto v=_mm_madd_epi16(b,_mm_loadu_si128((const __m128i*)coef));
  v=_mm_add_epi32(v,_mm_srli_si128(v,8));
  return _mm_cvtsi128_si32(_mm_add_epi32(v,_mm_srli_si128(v,4)))*64;
 }
 inline int pool(int y,int stage,int u,int sum,int raw)const{
  int tilt=2955*fix3::scaleof(u);
  int v=4096*sum+clamp(raw,-786432,786432);
  return raw+y+64*threshold[stage-1]-tilt-((v+8)>>4);
 }
};
template<int F>struct Directions {
 static_assert(F==2||F==7||F==10||F==18);
 static constexpr bool band=(F==10||F==18);
 static constexpr int span=F==7?1248:F==2?2304:F==10?2064:2832;
 uint8_t bytes[span]{};
 inline __m256i packed(int j,int t)const{
  unsigned exponent=(unsigned(bytes[1152+2*j])+256*bytes[1153+2*j])>>(4*t);
  return _mm256_sll_epi16(bank23::decoded(bytes+24*j+8*t,8),_mm_cvtsi32_si128(exponent&15));
 }
 inline __m256i peak(int j)const{
  int offset=F==10?1536:2304;
  auto v=_mm_loadu_si128((const __m128i*)(bytes+offset+16*j));
  unsigned k=(bytes[offset+512+(j/2)]>>(4*(j&1)))&15;
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(v),_mm_cvtsi32_si128(k));
 }
 inline __m256i evaluate(int j,int u,int s)const{
  int v=(clamp(s,-127,127)+1)>>1,l=(u>>1)-128;
  __m256i base;
  if constexpr(F==7){
   auto a=packed(j,0),b=packed(j,1),c=packed(j,2);
   b=_mm256_mulhrs_epi16(_mm256_slli_epi16(b,3),_mm256_set1_epi16(128*v));
   c=_mm256_mulhrs_epi16(_mm256_slli_epi16(c,2),_mm256_set1_epi16(128*l));
   base=_mm256_add_epi16(a,_mm256_add_epi16(b,c));
  }else{
   auto x=_mm256_loadu_si256((const __m256i*)(bytes+j*32));
   auto y=_mm256_maddubs_epi16(x,_mm256_set1_epi16(int16_t(32+256*v)));
   base=_mm256_srai_epi16(_mm256_add_epi16(y,_mm256_set1_epi16(8-128*(32+v))),4);
   if constexpr(F!=10){
    auto c=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)(bytes+1536+j*16)));
    base=_mm256_add_epi16(base,_mm256_mulhrs_epi16(_mm256_slli_epi16(c,3),_mm256_set1_epi16(128*l)));
   }
  }
  if constexpr(band)return _mm256_add_epi16(base,peak(u>>4));
  return base;
 }
};
}
