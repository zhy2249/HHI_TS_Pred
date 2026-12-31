#pragma once
#include "packed.hpp"
#include <immintrin.h>
template<bool Four>struct Instance {
 BitBank<Four> weights;
 void init(){
  ifstream in(Four?"release/four.d6":"release/shift.d6",ios::binary);
  in.read((char*)&weights,sizeof weights);
  if(!in||in.peek()!=EOF)throw runtime_error("missing weights");
  int mx[H]{},mv[H]{};
  for(int k=0;k<baseWrite;k++)if(nibble(weights.exp,k)>7)throw runtime_error("bad scale");
  for(int ch=0;ch<H;ch++){
   for(int g=0;g<3;g++){
    int total=1024;
    for(int i=0;i<F;i++){
     int off=(i<6?i:i+6*g)*64,top=0;
     for(int k=off;k<off+64;k++)top=max(top,abs(weights.weight(k,ch))*(1<<nibble(weights.exp,k)));
     total+=top;
    }
    mx[ch]=max(mx[ch],total);
   }
   int ix[]={baseRead,baseRead+Events,baseRead+Events+48,baseRead+Events+80,baseWrite};
   for(int i=0;i<4;i++){
    int top=0;for(int k=ix[i];k<ix[i+1];k++)top=max(top,abs(weights.weight(k,ch))*(1<<nibble(weights.exp,k)));
    mv[ch]+=top;
   }
   if(mx[ch]>=32768||mv[ch]>=32768)throw runtime_error("potential 16-bit overflow");
  }
  long long bound=inner_product(mx,mx+H,mv,int64_t{});if(bound>=INT_MAX)throw runtime_error("potential dot overflow");
  for(int i=0;i<2*Events*H;i++)if(nibble(weights.alpha,i)==15)throw runtime_error("wrong shift");
  cerr<<(Four?"S4":"S8")<<" input "<<*max_element(mx,mx+H)<<" read "<<*max_element(mv,mv+H)<<" dot "<<bound<<endl;
 }
 static inline __m128i get4(const U*ptr){
  __m128i source=_mm_loadl_epi64((const __m128i*)ptr);
  __m128i high=_mm_srli_epi16(source,4);
  return _mm_and_si128(_mm_unpacklo_epi8(source,high),_mm_set1_epi8(15));
 }
 inline __m256i raw(int k)const{
  if constexpr(Four)return _mm256_cvtepi8_epi16(_mm_sub_epi8(get4(weights.terms+8*k),_mm_set1_epi8(7)));
  return _mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)(weights.terms+16*k)));
 }
 inline __m256i expand(int k)const{return _mm256_sll_epi16(raw(k),_mm_cvtsi32_si128(nibble(weights.exp,k)));}
 inline int read(const State&s,const Atom&v)const{
  if(v.pass())return v.r;
  __m256i x=_mm256_loadu_si256((const __m256i*)s.h),y=expand(baseRead+v.id);
  for(int i=0;i<F;i++)x=_mm256_add_epi16(x,expand(v.in(i)));
  for(int i=1;i<4;i++)y=_mm256_add_epi16(y,expand(baseRead+v.out(i)));
  __m256i z=_mm256_madd_epi16(x,y);__m128i a=_mm_add_epi32(_mm256_extracti128_si256(z,1),_mm256_castsi256_si128(z));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  return rmap(v.r,int(rnd(_mm_cvtsi128_si32(a),14)));
 }
 inline void update(State&s,const Atom&v,int y)const{
  if(v.pass())return;
  int k=int(v.id)*2+y;
  __m128i levels=_mm_setr_epi8(0,2,4,8,16,32,64,-128,-64,-32,-16,-8,-4,-2,-1,0);
  __m128i coeff=_mm_shuffle_epi8(levels,get4(weights.alpha+k*8));
  __m256i A=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  __m256i U0=_mm256_slli_epi16(raw(baseWrite+k),Four?7:3);
  __m256i diff=_mm256_sub_epi16(_mm256_loadu_si256((const __m256i*)s.h),U0);
  __m256i prod=_mm256_mulhrs_epi16(A,_mm256_abs_epi16(diff));
  auto out=_mm256_add_epi16(U0,_mm256_sign_epi16(prod,diff));_mm256_storeu_si256((__m256i*)s.h,out);
 }
};
