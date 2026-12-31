#pragma once
#include "shared11.hpp"
namespace byte17 {
using namespace forecast11;
template<int M>struct State17{
 Line11 trace[M],queue,beta;
};
template<int M>struct Policy17{
 uint16_t choose;
 uint8_t prior,step;
 uint8_t packed[M][16];
 inline __m256i expand(int j,__m256i&rate)const{
  auto u=_mm256_cvtepu8_epi16(_mm_loadu_si128((const __m128i*)packed[j]));
  auto right=_mm256_srli_epi32(u,20);
  auto left=_mm256_and_si256(_mm256_srli_epi32(u,4),_mm256_set1_epi32(15));
  rate=_mm256_or_si256(_mm256_sllv_epi32(_mm256_set1_epi32(1),left),_mm256_sllv_epi32(_mm256_set1_epi32(65536),right));
  return _mm256_sll_epi16(_mm256_and_si256(u,_mm256_set1_epi16(15)),_mm_cvtsi32_si128((step>>(4*j))&15));
 }
};
template<int M>struct alignas(32) Bank17{
 static_assert(M==1||M==2);
 Policy17<M> data[47]{};
 State17<M> memory[47]{};
 uint8_t count[47]{};
 __m256i features{};
 int pending=0;
 void reset(){
  std::memset(memory,0,sizeof memory);
  std::memset(count,0,sizeof count);
  pending=0;features=_mm256_setzero_si256();
 }
 static inline int group(int t){
  assert(t>=0&&t<49&&t!=37&&t!=38);
  return t-2*(t>=39);
 }
 void load(const std::string&name,uint64_t check){
  constexpr int width=4+16*M;uint8_t blob[47][width]{};
  std::ifstream f(name,std::ios::binary);f.read((char*)blob,sizeof blob);
  if(!f||f.peek()!=EOF)throw std::runtime_error("missing or incomplete feedback parameters");
  uint64_t sum=0;
  for(int t=0;t<47;t++){
   auto&u=data[t];auto&r=blob[t];for(auto v:r)sum=65599*sum+v;
   static_assert(sizeof u==width);std::memcpy(&u,r,width);
   for(int k=0;k<M;k++){
    int e=(r[3]>>(4*k))&15;
    if(e>11)throw std::runtime_error("feedback gain outside supported range");
    for(int j=0;j<16;j++){
     int pair=r[4+16*k+j],log=pair>>4;
     if(log>13)throw std::runtime_error("invalid feedback decay");

    }
   }
  }
  if(check&&check!=sum)throw std::runtime_error("feedback fingerprint mismatch");
  reset();
 }
 inline __m256i read(int task,__m256i ctrl,__m256i hidden,__m256i& X,int total){
  int n=group(task);const auto&param=data[n];
  X=Learner11<1,2>::choose(ctrl,hidden,256*param.prior);
  auto v=_mm256_insert_epi16(ctrl,clamp(total,-96,96),5);
  features=Learner11<1,2>::choose(v,hidden,param.choose);
  return _mm256_madd_epi16(features,memory[n].beta.load());
 }
 inline void observe(int task,int y){
  int n=group(task);auto&row=memory[n];
  int d=1024*y-(pending==512?512:2*pending+1);
  auto z=_mm256_mulhrs_epi16(_mm256_slli_epi16(features,2),_mm256_set1_epi16(int16_t(32*d)));
  auto v=_mm256_add_epi16(row.queue.load(),z);
  if(++count[n]<4){row.queue.set(v);return;}
  count[n]=0;row.queue.set(_mm256_setzero_si256());
  auto&param=data[n];
  __m256i prev[M],gain[M];
  for(int j=0;j<M;j++){
   auto a=row.trace[j].load();
   __m256i rate;gain[j]=param.expand(j,rate);
   auto b=_mm256_sub_epi16(a,_mm256_mulhrs_epi16(a,rate));
   prev[j]=_mm256_adds_epi16(b,v);row.trace[j].set(prev[j]);
  }
  auto h=prev[0],g=gain[0];
  auto k=_mm256_setzero_si256(),l=_mm256_setzero_si256();
  if constexpr(M==2){k=prev[1];l=gain[1];}
  auto lo=_mm256_madd_epi16(_mm256_unpacklo_epi16(h,k),_mm256_unpacklo_epi16(g,l));
  auto hi=_mm256_madd_epi16(_mm256_unpackhi_epi16(h,k),_mm256_unpackhi_epi16(g,l));
  auto shift=[](__m256i x){return _mm256_srai_epi32(_mm256_add_epi32(x,_mm256_set1_epi32(256)),9);};
  row.beta.set(_mm256_packs_epi32(shift(lo),shift(hi)));
 }
};
}
