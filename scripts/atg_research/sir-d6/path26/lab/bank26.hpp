#pragma once
#include "bank23.hpp"
#include "unit24.hpp"
namespace bank26 {
using namespace bank23;
template<int N,bool Direct> struct Dictionary {
 static_assert((N==256||N==320||N==384)&&(!Direct||N==256));
 U index[1536],rows[(Direct?0:16)+N*(Direct?16:8)];
 inline const U* select(unsigned kind)const{
  return rows+(Direct?0:16)+((kind==1)?0:(N-256)*(Direct?16:8));
 }
 inline __m128i fetch(const U*page,unsigned i)const{
  if constexpr(Direct)return _mm_loadu_si128((const __m128i*)(page+16*index[i]));
  auto q=Instance<false>::get4(page+8*index[i]);
  return _mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)rows),q);
 }
 void validate()const{
  for(int g=0;g<3;g++){
   int low[16]{},high[16]{};
   for(int i=0;i<12;i++){
    int lo[16],hi[16];std::fill_n(lo,16,127);std::fill_n(hi,16,-128);
    auto p=select(i<6?1:g);
    for(int j=0;j<64;j++){
     auto x=fetch(p,64*(i+(i>=6?6*g:0))+j);int8_t z[16];memcpy(z,&x,16);
     for(int k=0;k<16;k++){lo[k]=min(lo[k],int(z[k]));hi[k]=max(hi[k],int(z[k]));}
    }
    for(int k=0;k<16;k++){low[k]+=lo[k];high[k]+=hi[k];}
   }
   for(int k=0;k<16;k++)if(low[k]<-128||high[k]>127)throw runtime_error("D6-26 signed lift");
  }
 }
};
template<int N,bool Direct>struct Data26:Dictionary<N,Direct>{
 static constexpr int F=18;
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
  if(!in||in.peek()!=EOF)throw runtime_error("D6-26 model length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  if(expected&&key!=expected)throw runtime_error("D6-26 model fingerprint");
  this->validate();
  for(unsigned z:alias)if((z&511)>=384)throw runtime_error("D6-26 direction");
 }
 template<int Source>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,int ix,int probability,int secondary,int rawDrive)const{
  auto x=Instance<false>::get4(event[(ix<<1)+y]);
  int j=(palette[ix]>>(4*y))&15;
  auto base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)lut[j][0]),x);
  auto coeff=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)lut[j][1]),x);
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
}
