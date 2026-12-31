#pragma once
#include "bank23.hpp"
#include "unit24.hpp"
namespace dense27 {
using namespace bank23;
struct Row{
 int8_t b[2][16];uint8_t a[2][16];
};
struct All{Row r[384];};
static thread_local const All*current=nullptr;
template<int F>struct Data24:Source23<true>{
 static constexpr int Form=2;
 uint16_t alias[1424]{};
 Atom18 records[384]{};
 U palette[384]{},event[768][8]{},lut[16][2][16]{};
 unit24::Directions<F> head;unit24::Path path;
 int8_t code[48][16][2]{};
 Lift18 lift{};
 // Form 0 = total, 1 = reuse, 2 = dual, 3 = full, 4 = direct, 5 = direct + offset, 6 = center
 static constexpr int records21=Form==0||Form==6?1:Form==1||Form==4?2:Form==3?4:3;

 U matrix[records21][96][8]{};
 void read18(const string&file,uint64_t expected){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("D6-24 model length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  if(expected&&key!=expected)throw runtime_error("D6-24 model fingerprint");
  this->validate();
  for(unsigned z:alias)if((z&511)>=384)throw runtime_error("D6-24 direction");
 }
 template<int Source>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,int ix,int probability,int secondary,int rawDrive)const{
  auto base=_mm_loadu_si128((const __m128i*)current->r[ix].b[y]);
  auto coeff=_mm_loadu_si128((const __m128i*)current->r[ix].a[y]);
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  auto v=_mm256_slli_epi16(_mm256_cvtepi8_epi16(base),3);
  int bit=2*f.group+y;
  
  int factor=64+64*y-probability;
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
static_assert(sizeof(Data24<2>)==27712);
static_assert(sizeof(Data24<7>)==26656);
static_assert(sizeof(Data24<10>)==27472);
static_assert(sizeof(Data24<18>)==28240);
}
