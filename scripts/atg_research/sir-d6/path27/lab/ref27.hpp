#pragma once
#include "field25.hpp"
namespace dwell27 {
using namespace span25;
inline void save27(const string&k,const string&v){p5::save5("path27/tables/"+k+".csv",v.data(),v.size());}
struct Reference: Full{
 bool permitted(int y)const{return !writing&&(!hist.level||!y||hist.part==7);}
 inline auto apply(int y)const{
  auto b=state;
  if(permitted(y)){
   int z=role==37?0:amount;
   int v=clamp(addr14::rd(355*(z+4*stage),9),-128,128);
   int prob=role==37?32:unit24::memory(raw,z);
   net.template write<1>(b,word,feed,y,v,token&511,prob,role==37?0:secondary,0);
  }
  return b;
 }
 inline __m256i readvec()const{
  auto v=_mm256_sll_epi16(bank23::decoded(slot().read),_mm_cvtsi32_si128((token>>9)&7));
  v=_mm256_add_epi16(v,net.head.evaluate(word.group,role==37?256:raw,role==37?0:amount));
  if(word.kind)v=_mm256_add_epi16(v,projected);
  assert(_mm256_testz_si256(_mm256_xor_si256(_mm256_madd_epi16(xx,v),ss),_mm256_set1_epi32(-1)));
  return v;
 }
 inline void decay(int y,float*out)const{
  if(!permitted(y)){std::fill_n(out,16,1.f);return;}
  int id=token&511;int j=net.palette[id]>>(4*y)&15;
  auto x=Instance<false>::get4(net.event[2*id+y]);
  auto u=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)net.lut[j][1]),x);
  _mm256_storeu_ps(out,_mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepu8_epi32(u)),_mm256_set1_ps(1.f/256)));
  _mm256_storeu_ps(out+8,_mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepu8_epi32(_mm_srli_si128(u,8))),_mm256_set1_ps(1.f/256)));
 }
};
inline double prior27(int q){return q==512?.5:(q+.5)/512.;}
inline double derivative(const Reference&r){
 return abs(r.stage)==48?0.0:(r.hist.level&&r.hist.part>0?15./16:1.)*M_LN2/262144;
}
struct Probe: Reference {
 int16_t old27[16]{};
 void commit(int y){
  auto shadow=apply(y);Full::commit(y);assert(!memcmp(shadow.h,state.h,32));
 }
};
}
