#pragma once
#include <immintrin.h>
#include <cstdint>
namespace gradient35 {
struct Plan{int schedule,shift;};
static inline int bank(int plan,int k){
 switch(plan){
  case 0:return k;
  case 1:return std::min(4,k);
  case 2:return 0;
  case 3:return std::min(1,k);
  case 4:return std::min(2,k);
  case 5:return std::min(3,k);
  case 6:return std::min(4,k);
  default:return 0;
 }
}
static inline int task(int k){return k==0?31:std::min(16,12+k);}
struct Learning{Learning(){} 
 __m128i banked[5]{},x0,weight;
 int read=0,key=-1,total=0,n=0,peak=0;
 unsigned prepare(const Plan&plan,int k,int base,int raw,__m128i x,const compact29::Params<1,false>*rate){
  if(plan.schedule==0)return step28::row(raw,base);
  int index=bank(plan.schedule,k);
  if(key!=index){
   key=index;x0=x;
   read=(step28::dot(_mm_madd_epi16(x0,_mm_mulhrs_epi16(banked[key],_mm_set1_epi16(8192))))+32)>>6;
   auto v=_mm_load_si128((const __m128i*)rate[task(index)].k[0]);
   weight=_mm_mulhrs_epi16(_mm_slli_epi16(x0,4),v);
   total=0;n++;
  }
  return step28::row(raw,base+read);
 }
 void post(const Plan&plan,int k,int y,int q){
  if(plan.schedule==0)return;
  total+=1024*y-2*q-1;
  if(!y||k==7||bank(plan.schedule,k+1)!=key||plan.schedule==1){
   int d=total;
   if(plan.shift>=0)d=(d+(plan.shift?1<<(plan.shift-1):0))>>plan.shift;
   else d*=2;
   peak=std::max(peak,std::abs(d));
   __m128i z;
   if(std::abs(d)<=1023)z=_mm_mulhrs_epi16(weight,_mm_set1_epi16(d*32));
   else{
    alignas(16) int16_t u[8];_mm_store_si128((__m128i*)u,weight);
    for(auto&b:u)b=int16_t(std::clamp((int(b)*d+512)>>10,-32768,32767));
    z=_mm_load_si128((const __m128i*)u);
   }
   banked[key]=_mm_adds_epi16(banked[key],z);key=-1;
  }
 }
};
}
