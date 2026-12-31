#pragma once
#include "coordinates.hpp"
namespace survivor {
using Teacher=joined24::Engine<18>;
inline int sum4(__m128i x){
 x=_mm_add_epi32(x,_mm_srli_si128(x,8));x=_mm_add_epi32(x,_mm_srli_si128(x,4));
 return _mm_cvtsi128_si32(x);
}
template<int N,int G>struct Path:Teacher {
 static_assert(N==0||N==16||N==32||N==56);
 static_assert(G==0||G==8);
 alignas(32) int16_t weight[2][N?N:1]{};
 int16_t slope=0;
 std::array<uint8_t,G> idx{},gain{};
 __m128i state25{},move25{},decay{};
 int level=0,step=0,err=0;
 void reset(){
  Teacher::reset();state25=move25=_mm_setzero_si128();level=step=err=0;
 }
 void load25(const string&file,const string&dir,uint64_t check,uint64_t echeck=0,uint64_t pcheck=0){
  static_assert(sizeof(net)==28240&&sizeof(adapt.prog)==2256);
  ifstream in(file,ios::binary);uint64_t key=0;
  auto take=[&](void*dst,size_t n){
   in.read((char*)dst,n);if(!in)throw runtime_error("D6-25 short model");
   for(size_t i=0;i<n;i++)key=key*65599+((const uint8_t*)dst)[i];
  };
  if constexpr(!N){take(&net,sizeof(net));take(adapt.prog,sizeof(adapt.prog));}
  else{
   auto*b=(uint8_t*)&net;
   constexpr int start=2304+4096+2848+3072+7040;
   if(net.head.bytes!=b+start)throw runtime_error("D6-25 ABI");
   constexpr int u=start+14*32,v=start+1536+14*16;
   take(b,u);memset(b+u,0,96);take(b+u+96,v-u-96);
   memset(b+v,0,48);take(b+v+48,sizeof(net)-v-48);
   take(adapt.prog,14*48);memset(adapt.prog+14,0,3*48);take(adapt.prog+17,30*48);
   take(weight,sizeof weight);take(&slope,2);
   if constexpr(G){
    take(idx.data(),G);take(gain.data(),G);
    alignas(16) int16_t h[8];
    for(int j=0;j<G;j++){
     if(idx[j]>=112||idx[j]%56>=N||gain[j]>127)throw runtime_error("D6-25 invalid feedback");
     h[j]=idx[j]<56?31744:32752;idx[j]%=56;
    }
    decay=_mm_load_si128((const __m128i*)h);
   }
  }
  if(in.peek()!=EOF||key!=check)throw runtime_error("D6-25 wrong model fingerprint");
  net.validate();for(auto z:net.alias)if((z&511)>=384)throw runtime_error("D6-25 invalid alias");
  map.load(dir,echeck);width=2048;filter.load(dir,pcheck);reset();
 }
 inline void prepare(const Side&s){
  Coordinates c;c.fix<N>(*this,raw,adapt.pending,s,reg==7);
  auto x=_mm256_setzero_si256(),y=x;
  for(int i=0;i<N-N%16;i+=16){
   auto z=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)(c.z+i)));
   x=_mm256_add_epi32(x,_mm256_madd_epi16(z,_mm256_loadu_si256((const __m256i*)(weight[0]+i))));
   y=_mm256_add_epi32(y,_mm256_madd_epi16(z,_mm256_loadu_si256((const __m256i*)(weight[1]+i))));
  }
  auto a=_mm_add_epi32(_mm256_castsi256_si128(x),_mm256_extracti128_si256(x,1));
  auto b=_mm_add_epi32(_mm256_castsi256_si128(y),_mm256_extracti128_si256(y,1));
  if constexpr(N==56){
   auto z=_mm_cvtepi8_epi16(_mm_loadl_epi64((const __m128i*)(c.z+48)));
   a=_mm_add_epi32(a,_mm_madd_epi16(z,_mm_loadu_si128((const __m128i*)(weight[0]+48))));
   b=_mm_add_epi32(b,_mm_madd_epi16(z,_mm_loadu_si128((const __m128i*)(weight[1]+48))));
  }
  level=(sum4(a)+32)>>6;step=(sum4(b)+32)>>6;
  if constexpr(G){
   alignas(16) int16_t h[8];
   for(int j=0;j<G;j++)h[j]=(c.z[idx[j]]*gain[j]+8)>>4;
   move25=_mm_load_si128((const __m128i*)h);
   level+=clamp((sum4(_mm_madd_epi16(move25,state25))+128)>>8,-4096,4096);err=0;
  }
 }
 inline int suffix(const Event&e,const Side&s){
  if constexpr(N==0)return Teacher::query(e,s);
  unsigned k=s.val[12];
  if(!hist.ongoing||k!=unsigned(hist.part+1)||k>7||k<2||word.kind!=1)throw runtime_error("D6-25 invalid suffix");
  if(k==2)prepare(s);else level+=step;
  raw=e.u;role=t=e.role;word.id=e.c;word.group=e.role;hist.part=k;token=net.alias[e.c];
  int v=clamp(level+fix3::scaleof(e.u)*slope,-96*256,96*256);
  int r=(v+128)>>8;
  row=unit24::interval(e.u,r);
  stage=clamp((v-amount*64-256*filter.shift+128)>>8,-48,48);
  return record=forecast11::project11(row,v-256*r);
 }
 inline int query(const Event&e,const Side&s){
  if(e.role>=14&&e.role<=16)return suffix(e,s);
  return Teacher::query(e,s);
 }
 inline void commit(int y){
  if constexpr(N==0){Teacher::commit(y);return;}
  if(t<14||t>16){Teacher::commit(y);return;}
  bool end=!y||hist.part==7;
  if constexpr(G){
   err+=1024*y-2*record-1;
   if(end){
    auto d=_mm_mulhrs_epi16(_mm_slli_epi16(move25,5),_mm_set1_epi16(err*4));
    state25=_mm_adds_epi16(_mm_mulhrs_epi16(decay,state25),d);
   }
  }
  if(end)feed=same;
  joined24::ArcCore<18>::commit(y);
  filter.write(row,record,y,hist.ongoing);edge.push<0>(t,record,y);
 }
};
}
