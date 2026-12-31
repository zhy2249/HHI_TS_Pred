#pragma once
#include "sparse9.hpp"
#include "bytes17.hpp"
#include "addr14.hpp"
#include "lag12.hpp"
#include "priors12.hpp"
namespace direct18{
using namespace edge7;
static inline __m256i decoded(const U*ptr,int offset=7){
 return _mm256_cvtepi8_epi16(_mm_sub_epi8(Instance<false>::get4(ptr),_mm_set1_epi8(offset)));
}
template<bool Fine>struct Source18;
template<>struct Source18<true>{
 uint16_t address[1536]{};
 U table[512][8]{};
 inline __m256i expand(int i)const{
  int a=address[i];
  return _mm256_sll_epi16(decoded(table[a&1023]),_mm_cvtsi32_si128(a>>10));
 }
 void validate(){
  for(unsigned k:address)if((k&1023)>=512||(k>>10)>8)throw runtime_error("D6-18 input mapping");
 }
};
template<>struct Source18<false>{
 U address[1536]{};
 int8_t table[256][16]{};
 inline __m256i expand(int i)const{
  return _mm256_slli_epi16(_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)table[address[i]])),3);
 }
 void validate(){}
};
struct Atom18{
 U read[8],control[4];
 inline __m128i weights()const{
  int v;std::memcpy(&v,control,4);
  auto a=_mm_cvtsi32_si128(v);
  auto b=_mm_unpacklo_epi8(a,_mm_srli_epi16(a,4));
  return _mm_cvtepi8_epi16(_mm_sub_epi8(_mm_and_si128(b,_mm_set1_epi8(15)),_mm_set1_epi8(7)));
 }
};
struct Lift18{
 U exp[128]{},weights[256][8]{};
 inline __m256i get(int i)const{
  return _mm256_sll_epi16(decoded(weights[i]),_mm_cvtsi32_si128(nibble(exp,i)));
 }
};
template<bool Fine>struct Data18:Source18<Fine>{
 uint16_t alias[1424]{};
 Atom18 records[384]{};
 U palette[384]{},event[768][8]{},lut[16][2][16]{};
 U exp[48]{},rest[96][16]{},code[384][8]{};
 Lift18 lift{};
 U drift[144][8]{};
 void read18(const string&file,uint64_t expected){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("D6-18 model length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  if(expected&&key!=expected)throw runtime_error("D6-18 model fingerprint");
  this->validate();
  for(unsigned z:alias)if((z&511)>=384||((z>>9)&15)>8)throw runtime_error("D6-18 direction");
 }
 inline __m256i extra(int i)const{
  auto x=_mm_loadu_si128((const __m128i*)rest[i]);
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(x),_mm_cvtsi32_si128(nibble(exp,i)));
 }
 inline __m256i move(int k)const{return _mm256_mullo_epi16(decoded(drift[k],8),_mm256_set1_epi16(13));}
 template<int Speed>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,int ix)const{
  auto x=Instance<false>::get4(event[(ix<<1)+y]);
  int j=(palette[ix]>>(4*y))&15;
  auto base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)lut[j][0]),x);
  auto coeff=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)lut[j][1]),x);
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  auto v=_mm256_slli_epi16(_mm256_cvtepi8_epi16(base),3);
  auto k=decoded(code[keyRow(4,f,y)],5);
  auto off=move(2*f.group+y);
  auto hist=_mm256_loadu_si256((const __m256i*)s.h);
  __m256i u;
  if constexpr(Speed&1){
   auto lim=_mm256_max_epi16(_mm256_set1_epi16(-6000),_mm256_min_epi16(_mm256_set1_epi16(6000),b));
   auto adjust=_mm256_mulhrs_epi16(_mm256_slli_epi16(lim,2),_mm256_slli_epi16(k,11));
   auto bias=_mm256_mulhrs_epi16(_mm256_slli_epi16(off,6),_mm256_set1_epi16(int16_t(drive*64)));
   u=_mm256_add_epi16(_mm256_sub_epi16(v,adjust),bias);
  }else{
   auto prod=_mm256_mullo_epi16(_mm256_min_epi16(_mm256_abs_epi16(b),_mm256_set1_epi16(6000)),_mm256_abs_epi16(k));
   auto val=_mm256_sign_epi16(_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(prod,_mm256_set1_epi16(2)),2),k),b);
   auto term=_mm256_mullo_epi16(off,_mm256_set1_epi16(drive));
   auto bias=_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(_mm256_abs_epi16(term),_mm256_set1_epi16(4)),3),term);
   u=_mm256_add_epi16(_mm256_sub_epi16(v,val),bias);
  }
  u=_mm256_max_epi16(_mm256_set1_epi16(-16128),_mm256_min_epi16(_mm256_set1_epi16(16128),u));
  auto diff=_mm256_sub_epi16(hist,u);
  if constexpr(Speed&1)
   _mm256_storeu_si256((__m256i*)s.h,_mm256_add_epi16(u,_mm256_mulhrs_epi16(a,diff)));
  else{
   auto prod=_mm256_mulhrs_epi16(a,_mm256_abs_epi16(diff));
   _mm256_storeu_si256((__m256i*)s.h,_mm256_add_epi16(u,_mm256_sign_epi16(prod,diff)));
  }
 }
};
static_assert(sizeof(Data18<true>)==29648);
static_assert(sizeof(Data18<false>)==28112);
}
