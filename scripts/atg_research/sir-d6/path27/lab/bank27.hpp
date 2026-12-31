#pragma once
#include "bank23.hpp"
#include "unit24.hpp"
namespace bank27 {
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
   for(int k=0;k<16;k++)if(low[k]<-128||high[k]>127)throw runtime_error("D6-27 signed lift");
  }
 }
};
struct Pending {
 __m128i symbols{};
 int bank=0;
};
template<int K,int Bits>struct Data27:Dictionary<384,false>{
 static_assert(K==16||K==32);
 static_assert(Bits==3||Bits==4);
 static constexpr int F=18;
 static constexpr int Form=2;
 U address[1424]{};
 struct Slot{uint16_t tag;U read[2*Bits];U update[8];} records[384]{};
 static_assert(sizeof(Slot)==10+2*Bits);
 U prog[K][2][2][16]{};
 struct Empty{};
 struct Coarse{int8_t v[K][8];};
 [[no_unique_address]] std::conditional_t<Bits==3,Coarse,Empty> levels{};
 inline __m256i fetch27(int id,int&token,Pending&q)const{
  unsigned i=address[id]+(unsigned(id-168)<1035?0u:128u);
  auto&v=records[i];
  auto w=_mm_loadu_si128((const __m128i*)&v);
  unsigned a=_mm_extract_epi16(w,0);q.bank=a>>7;
  token=int(i+((a&127)<<9));
  __m128i tags,dir;
  if constexpr(Bits==3){
   tags=_mm_srli_si128(w,8);
   auto packed=static_cast<uint64_t>(_mm_cvtsi128_si64(w))>>16;
   constexpr uint64_t spread=0x0707070707070707ULL;
   auto fields=_mm_set_epi64x(_pdep_u64(packed>>24,spread),_pdep_u64(packed,spread));
   dir=_mm_shuffle_epi8(_mm_loadl_epi64((const __m128i*)levels.v[q.bank]),fields);
  }else{
   tags=_mm_loadl_epi64((const __m128i*)v.update);
   dir=_mm_sub_epi8(Instance<false>::get4(v.read),_mm_set1_epi8(7));
  }
  q.symbols=_mm_and_si128(_mm_unpacklo_epi8(tags,_mm_srli_epi16(tags,4)),_mm_set1_epi8(15));
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(dir),_mm_cvtsi32_si128(a&7));
 }
 unit24::Directions<F> head;unit24::Path path;
 int8_t code[48][16][2]{};
 Lift18 lift{};
 // Form 0 = total, 1 = reuse, 2 = dual, 3 = full, 4 = direct, 5 = direct + offset, 6 = center
 static constexpr int records21=Form==0||Form==6?1:Form==1||Form==4?2:Form==3?4:3;

 U matrix[records21][96][8]{};
 void read18(const string&file,uint64_t expected){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("D6-27 model length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  if(expected&&key!=expected)throw runtime_error("D6-27 model fingerprint");
  this->validate();
  for(auto&v:records)if((v.tag>>7)>=K)throw runtime_error("D6-27 invalid bank");
 }
 template<int Source>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,const Pending&slot,int probability,int secondary,int rawDrive)const{
  const auto&p=prog[slot.bank][y];auto x=slot.symbols;
  auto base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)p[0]),x);
  auto coeff=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)p[1]),x);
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
