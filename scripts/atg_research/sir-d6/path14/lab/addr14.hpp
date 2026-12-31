#pragma once
#include <immintrin.h>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include "fixed.hpp"
namespace addr14{
template<int P>struct Map;
template<>struct Map<0>{
 static constexpr int bytes=0,nx=3056,nw=2182;
 int coeff(int i)const{return i;}int write(int i)const{return i;}
};
template<>struct Map<1>{
 static constexpr int bytes=830,nx=2259,nw=1797;
 uint8_t data[bytes];
 template<int N>static inline int rank(const uint8_t*p,int i){
  uint64_t mask;uint16_t base;
  std::memcpy(&mask,p+8*(i>>6),8);
  std::memcpy(&base,p+8*N+2*(i>>6),2);
  int j=i&63;return (base+__builtin_popcountll(_bzhi_u64(mask,j)))&-int((mask>>j)&1);
 }
 int coeff(int i)const{return rank<48>(data,i);}
 int write(int i)const{return rank<35>(data+480,i);}
};
template<>struct Map<2>{
 static constexpr int bytes=10476,nx=2259,nw=1797;
 uint16_t id[3056],out[2182];
 int coeff(int i)const{return id[i];}int write(int i)const{return out[i];}
};
static inline int rd(int a,int s){return(a+(1<<(s-1))-(a<0))>>s;}
inline int soft(int x){
 int y=std::abs(x);
 return (x<0?-1:1)*(y>=12?16:y>=6?8:y>=3?4:y);
}
static inline fix3::Read project(const fix3::Bin&b,int correction,int tick){
 int x=soft(correction+fix3::scaleadd(tick));
 return {x,std::clamp(tick+std::clamp(rd(b.active.dc+b.active.ac*x,6),-16,16),-48,48)};
}
static inline void observe(fix3::Bin&b,fix3::Read prev,int q,int y){
 int p=q==512?512:2*q+1;int v=std::min(p,1024-p),x=prev.x;
 int h=64>>((v<130)+(v<55)+(v<23));int d=rd(1024*y-p,2);
 b.sum+=d+rd(h*3*b.active.dc,12);
 b.cross+=x*(d+rd(h*3*b.active.ac*x,12));b.h+=h;b.hx+=h*x*x;
 if(++b.count==8){
  b.count=0;b.active=b.pending;
  b.pending.dc=int16_t(std::clamp(fix3::approx(b.sum,b.h+6144),-1024,1024));
  b.pending.ac=int16_t(std::clamp(fix3::approx(b.cross,b.hx+393216),-256,256));
  b.sum-=rd(b.sum,9);b.cross-=rd(b.cross,9);b.h-=rd(b.h,9);b.hx-=rd(b.hx,9);
 }
}
inline int direct(const int8_t*w,int u,int m,int v,int b,int q,int k,int h,int slope,int scale){
 auto rows=_mm_setr_epi32(m-u,v-m,b-v,q-b);
 auto changes=_mm_srai_epi32(_mm_add_epi32(_mm_mullo_epi32(rows,_mm_set1_epi32(slope)),_mm_set1_epi32(128)),8);
 int t=(128*std::clamp(k,-30,30)+3841)/3-1280;
 int y=(256*std::clamp(h,-15,15)+3841)/3-1280;
 auto a=_mm_setr_epi16(512,short(32*scale),short(t),short(y),0,0,0,0);
 auto x=_mm_shuffle_epi32(_mm_unpacklo_epi64(a,_mm_packs_epi32(changes,changes)),_MM_SHUFFLE(1,3,2,0));
 x=_mm_min_epi16(_mm_set1_epi16(1280),_mm_max_epi16(_mm_set1_epi16(-1280),x));
 auto weights=_mm_cvtepi8_epi16(_mm_loadl_epi64((const __m128i*)w));
 auto d=_mm_madd_epi16(weights,x);
 d=_mm_add_epi32(d,_mm_srli_si128(d,8));
 int sum=_mm_cvtsi128_si32(_mm_add_epi32(d,_mm_srli_si128(d,4)));
 int p=2*q+1;
 int delta=std::clamp((sum+4)>>3,-12288,12288);
 return std::clamp(q+int((int64_t(p)*(1024-p)*delta+(1<<24))>>25),0,511);
}
}
