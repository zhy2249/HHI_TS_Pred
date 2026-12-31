#pragma once
#include "root23.hpp"
namespace root23{
struct Small{
 uint8_t key[8],gain[8];int8_t origin[8];
 inline __m128i project(__m128i a,__m128i b)const{
  auto m=_mm_loadl_epi64((const __m128i*)key);
  auto z=_mm_or_si128(_mm_shuffle_epi8(a,m),_mm_shuffle_epi8(b,_mm_xor_si128(m,_mm_set1_epi8(-128))));
  auto g=_mm_loadl_epi64((const __m128i*)gain);
  return _mm_mulhrs_epi16(_mm_slli_epi16(_mm_cvtepi8_epi16(z),4),_mm_slli_epi16(_mm_cvtepu8_epi16(g),7));
 }
 inline __m128i base()const{return _mm_slli_epi16(_mm_cvtepi8_epi16(_mm_loadl_epi64((const __m128i*)origin)),6);}
};
static_assert(sizeof(Small)==24);
struct alignas(16) Tiny{
 int16_t h[8];
 __m128i load()const{return _mm_load_si128((const __m128i*)h);}
 void set(__m128i z){_mm_store_si128((__m128i*)h,z);}
};
template<int W,int R,bool Var>struct Live{
 static_assert(W==8||W==16);static_assert(W!=8||!Var);
 using Program=std::conditional_t<W==8,Small,Selector>;
 using Vector=std::conditional_t<W==8,Tiny,Line11>;
 Program prog[47]{};
 Vector memory[47]{};
 Vector queue[R==1?1:47]{};
 uint8_t counts[R==1?1:47]{};
 Vector direction{};
 int tag=0,pending=0;
 void load(const std::string&file,uint64_t check){
  std::ifstream f(file,std::ios::binary);f.read((char*)prog,sizeof prog);
  if(!f||f.peek()!=EOF)throw std::runtime_error("D6-23 bad pulse size");
  uint64_t s=0;for(size_t i=0;i<sizeof prog;i++)s=s*65599+((const uint8_t*)prog)[i];
  if(check&&s!=check)throw std::runtime_error("D6-23 pulse mismatch");
 }
 void reset(){
  std::memset(memory,0,sizeof memory);std::memset(queue,0,sizeof queue);std::memset(counts,0,sizeof counts);tag=pending=0;direction.set(Vector{}.load());
 }
 template<class E>inline int read(const E&u,int t,int raw,int inc){
  int s=u.role==37?0:u.amount,d=u.role==37?0:u.secondary;
  int q=u.record;
  auto x=_mm_setr_epi16(32,(raw>>2)-64,s,4*u.stage,4*u.filter.shift,d,inc*8,(q-u.row)*8);
  auto p=_mm256_srai_epi32(_mm256_add_epi32(u.ss,_mm256_set1_epi32(512)),10);
  auto r=_mm_packs_epi32(_mm256_castsi256_si128(p),_mm256_extracti128_si256(p,1));
  auto a=_mm_packs_epi16(x,r);
  auto l=_mm256_srai_epi16(_mm256_add_epi16(u.xx,_mm256_set1_epi16(8)),4);
  auto b=_mm_packs_epi16(_mm256_castsi256_si128(l),_mm256_extracti128_si256(l,1));
  auto clip=[](__m128i x){return _mm_max_epi8(_mm_set1_epi8(-96),_mm_min_epi8(x,_mm_set1_epi8(96)));};
  int n=t-2*(t>=39);tag=n;const auto&ctrl=prog[n];
  int score=0;
  if constexpr(W==16){
   auto z=ctrl.template mapping<Var>(clip(a),clip(b));direction.set(z);
   score=sum23(z,_mm256_adds_epi16(memory[n].load(),ctrl.base()));
  }else{
   auto z=ctrl.project(clip(a),clip(b));direction.set(z);
   auto v=_mm_madd_epi16(z,_mm_adds_epi16(memory[n].load(),ctrl.base()));
   v=_mm_add_epi32(v,_mm_srli_si128(v,8));
   score=_mm_cvtsi128_si32(_mm_add_epi32(v,_mm_srli_si128(v,4)));
  }
  int dc=(u.token>>12)-8;
  return pending=finish23(q,(u.residue+32)>>6,score+8192*dc);
 }
 inline void observe(int y){
  auto&h=memory[tag];
  if constexpr(W==16){
   auto e=message(direction.load(),pending,y);
   if constexpr(R>1){
    e=_mm256_add_epi16(e,queue[tag].load());
    if(++counts[tag]<R){queue[tag].set(e);return;}
    counts[tag]=0;queue[tag].set(_mm256_setzero_si256());
   }
   auto k=prog[tag].template retention<R,Var>();h.set(_mm256_adds_epi16(_mm256_mulhrs_epi16(h.load(),k),e));
  }else{
   int d=y*1024-(pending==512?512:pending*2+1);
   auto e=_mm_mulhrs_epi16(_mm_slli_epi16(direction.load(),2),_mm_set1_epi16(int16_t(32*d)));
   if constexpr(R>1){
    e=_mm_add_epi16(e,queue[tag].load());
    if(++counts[tag]<R){queue[tag].set(e);return;}
    counts[tag]=0;queue[tag].set(_mm_setzero_si128());
   }
   auto k=_mm_unpacklo_epi64(_mm_set1_epi16(32768-256*R),_mm_set1_epi16(32768-4*R));
   h.set(_mm_adds_epi16(_mm_mulhrs_epi16(h.load(),k),e));
  }
 }
};
}
