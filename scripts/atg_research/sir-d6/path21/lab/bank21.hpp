#pragma once
#include "sparse9.hpp"
#include "bytes17.hpp"
#include "addr14.hpp"
#include "lag12.hpp"
#include "priors12.hpp"
namespace joint21{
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
  for(unsigned k:address)if((k&1023)>=512||(k>>10)>8)throw runtime_error("D6-21 input mapping");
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
template<int Form>struct Data21:Source18<true>{
 uint16_t alias[1424]{};
 Atom18 records[384]{};
 U palette[384]{},event[768][8]{},lut[16][2][16]{};
 U exp[48]{},rest[96][16]{};
 int8_t code[48][16][2]{};
 Lift18 lift{};
 // Form 0 = total, 1 = reuse, 2 = dual, 3 = full, 4 = direct, 5 = direct + offset, 6 = center
 static constexpr int records21=Form==0||Form==6?1:Form==1||Form==4?2:Form==3?4:3;
 U drift[48][8]{};
 U matrix[records21][96][8]{};
 void read18(const string&file,uint64_t expected){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("D6-21 model length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  if(expected&&key!=expected)throw runtime_error("D6-21 model fingerprint");
  this->validate();
  for(unsigned z:alias)if((z&511)>=384||((z>>9)&15)>8)throw runtime_error("D6-21 direction");
 }
 inline __m256i extra(int i)const{
  auto x=_mm_loadu_si128((const __m128i*)rest[i]);
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(x),_mm_cvtsi32_si128(nibble(exp,i)));
 }
 inline __m256i move(int k)const{return _mm256_mullo_epi16(decoded(drift[k-96],8),_mm256_set1_epi16(13));}
 template<int Source>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,int ix,int probability,int secondary,int rawDrive)const{
  auto x=Instance<false>::get4(event[(ix<<1)+y]);
  int j=(palette[ix]>>(4*y))&15;
  auto base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)lut[j][0]),x);
  auto coeff=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)lut[j][1]),x);
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  auto v=_mm256_slli_epi16(_mm256_cvtepi8_epi16(base),3);
  int bit=2*f.group+y;
  int pr=probability==512?512:2*probability+1;
  int factor=64+64*y-((pr+8)>>4);
  auto cp=_mm256_loadu_si256((const __m256i*)code[f.group]);
  auto k=_mm256_maddubs_epi16(_mm256_set1_epi16(int16_t(64+256*factor)),cp);
  auto hist=_mm256_loadu_si256((const __m256i*)s.h);
  auto lim=_mm256_max_epi16(_mm256_set1_epi16(-6000),_mm256_min_epi16(_mm256_set1_epi16(6000),b));
  auto adjust=_mm256_mulhrs_epi16(_mm256_slli_epi16(lim,2),_mm256_slli_epi16(k,2));
  auto mul=[&](int j,int value){return _mm256_mullo_epi16(decoded(matrix[j][bit],8),_mm256_set1_epi16(value));};
  auto u=_mm256_sub_epi16(v,adjust);
  u=_mm256_add_epi16(u,mul(0,2*drive));
  if constexpr(Form==3)u=_mm256_add_epi16(u,mul(1,2*rawDrive));
  if constexpr(Form!=0&&Form!=6){
   auto a=mul(Form==3?2:1,secondary);
   u=_mm256_add_epi16(u,_mm256_srai_epi16(_mm256_add_epi16(a,_mm256_set1_epi16(1)),1));
  }
  if constexpr(Form==2||Form==3||Form==5)
   u=_mm256_add_epi16(u,_mm256_slli_epi16(decoded(matrix[records21-1][bit],8),6));
  u=_mm256_max_epi16(_mm256_set1_epi16(-16128),_mm256_min_epi16(_mm256_set1_epi16(16128),u));
  auto diff=_mm256_sub_epi16(hist,u);
  _mm256_storeu_si256((__m256i*)s.h,_mm256_add_epi16(u,_mm256_mulhrs_epi16(a,diff)));
 }
};
static_assert(sizeof(Data21<0>)==28112);
static_assert(sizeof(Data21<1>)==28880);
static_assert(sizeof(Data21<2>)==29648);
static_assert(sizeof(Data21<3>)==30416);
}
