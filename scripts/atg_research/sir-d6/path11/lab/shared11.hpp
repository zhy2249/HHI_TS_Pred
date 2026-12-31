#pragma once
#include <cstdint>
#include <immintrin.h>
#include <algorithm>
#include <stdexcept>
#include <fstream>
#include <cstring>
#include <string>
namespace forecast11{
using std::clamp;
inline int up11(int x,int n){static_assert((-1>>1)==-1);return (x+(1<<(n-1)))>>n;}
inline int cap11(int x){return clamp(x,-96,96);}
inline int project11(int q,int delta){
 int p=q==512?512:2*q+1;
 int scale=(p*(1024-p)+8)>>4;
 int v=up11(delta*355,4)*scale;
 if(q==512){
  int a=(std::abs(v)+(1<<22))>>23;
  if(!a)return q;
  return v>0?255+((a+1)>>1):256-((a+1)>>1);
 }
 return clamp(q+up11(v,24),0,511);
}
struct alignas(32) Line11{
 int16_t u[16]{};
 inline __m256i load()const{return _mm256_load_si256((const __m256i*)u);}
 inline void set(__m256i v){_mm256_store_si256((__m256i*)u,v);}
};
inline __m256i clamp96(__m256i f){
 return _mm256_min_epi16(_mm256_max_epi16(f,_mm256_set1_epi16(-96)),_mm256_set1_epi16(96));
}
struct Channels11{
 Line11 high,low,queue,beta;
 template<int B>inline void update(__m256i f,int delta,const Line11*ws,bool emit){
  auto c=_mm256_mulhrs_epi16(_mm256_slli_epi16(f,2),_mm256_set1_epi16(int16_t(32*delta)));
  auto s=_mm256_add_epi16(c,queue.load());
  if(!emit){queue.set(s);return;}
  queue.set(_mm256_setzero_si256());
  auto h=high.load();auto l=low.load();
  auto a=_mm256_mulhrs_epi16(h,_mm256_set1_epi16(1<<(9+B)));
  auto b=_mm256_mulhrs_epi16(l,_mm256_set1_epi16(1<<(3+B)));
  h=_mm256_adds_epi16(_mm256_sub_epi16(h,a),s);
  l=_mm256_adds_epi16(_mm256_sub_epi16(l,b),s);
  high.set(h);low.set(l);
  auto x=ws[0].load(),y=ws[1].load();
  auto lo=_mm256_madd_epi16(_mm256_unpacklo_epi16(h,l),_mm256_unpacklo_epi16(x,y));
  auto hi=_mm256_madd_epi16(_mm256_unpackhi_epi16(h,l),_mm256_unpackhi_epi16(x,y));
  auto round=[](__m256i t){return _mm256_srai_epi32(_mm256_add_epi32(t,_mm256_set1_epi32(256)),9);};
  beta.set(_mm256_packs_epi32(round(lo),round(hi)));
 }
};
static_assert(sizeof(Channels11)==128);
inline int sum11(__m256i p){
 auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
 a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
 return _mm_cvtsi128_si32(a);
}
template<int N,int B>struct Learner11{
 static_assert(N==1||N==2);static_assert(B<=4);
 Line11 table[49][N][2]{};
 uint16_t masks[49]{};
 Channels11 state[49][N]{};
 uint8_t count[49]{};
 __m256i slots[N]{};
 void reset(){
  std::memset(state,0,sizeof state);std::memset(count,0,sizeof count);
 }
 void load(const std::string&file,uint64_t key){
  static_assert(N==1);
  std::ifstream f(file,std::ios::binary|std::ios::ate);auto size=f.tellg();
  const bool small=size==931;
  if(size!=1715&&!small)throw std::runtime_error("wrong forecast table size");
  uint8_t buf[1715];f.seekg(0);f.read((char*)buf,size);if(!f)throw std::runtime_error("bad forecast table");
  uint64_t d=0;for(int i=0;i<int(size);i++)d=d*65599+buf[i];if(key&&d!=key)throw std::runtime_error("wrong forecast table fingerprint");
  int start=small?784:1568;
  for(int t=0;t<49;t++){
   masks[t]=uint16_t(buf[start+49+t*2]+256*buf[start+50+t*2]);
   for(int j=0;j<2;j++){
    int e=(buf[start+t]>>(4*j))&15;
    for(int k=0;k<16;k++){
     int ix=t*32+j*16+k;
     int v=small?int((buf[ix/2]>>((ix%2)*4))&15)-7:int(int8_t(buf[ix]));
     int a=v*(1<<e);if(a<-32767||a>32767)throw std::runtime_error("invalid forecast amplitude");
     table[t][0][j].u[k]=int16_t(a);
    }
   }
  }
 }
 static inline __m256i choose(__m256i f,__m256i x,int mask){
  const auto m=_mm256_setr_epi16(1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,-32768);
  auto bits=_mm256_cmpeq_epi16(_mm256_and_si256(m,_mm256_set1_epi16(int16_t(mask))),m);
  return _mm256_blendv_epi8(f,x,bits);
 }
 inline int project(int t,int q,int original,int diff,int k,int path,int local,int edge,__m256i x,__m256i p){
  auto a=_mm_setr_epi16(32,original*2,diff*8,(8*k+(k>0)-(k<0))/3,16*path/3,8*local,edge*8,0);
  auto b=_mm256_srai_epi32(_mm256_add_epi32(p,_mm256_set1_epi32(512)),10);
  auto c=_mm_packs_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
  auto v=clamp96(_mm256_inserti128_si256(_mm256_castsi128_si256(a),c,1));
  auto h=clamp96(_mm256_srai_epi16(_mm256_add_epi16(x,_mm256_set1_epi16(8)),4));
  auto query=choose(v,h,masks[t]);
  slots[0]=query;
  auto w=_mm256_madd_epi16(query,state[t][0].beta.load());
  return project11(q,clamp(up11(sum11(w),8),-4096,4096));
 }
 inline void observe(int t,int q,int y){
  int delta=1024*y-(q==512?512:2*q+1);
  bool now=++count[t]==(1<<B);if(now)count[t]=0;
  for(int i=0;i<N;i++)state[t][i].template update<B>(slots[i],delta,table[t][i],now);
 }
};
}
