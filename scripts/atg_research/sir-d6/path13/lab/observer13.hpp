#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
namespace observation13{
struct Prior{
 uint16_t u0,u1,v0,v1;uint8_t rate,weight,neg,pos;
 unsigned row()const{
  static constexpr unsigned w[5]={10,12,16,20,22};
  if((weight>>3)>4||(weight&7)>4)std::abort();
  auto a=w[weight>>3],b=w[weight&7];return (v0*a+v1*b)>>(a+b<=32?11:12);
 }
};
static_assert(sizeof(Prior)==12);
template<class T>inline void sample(const T&p,unsigned raw){
 auto b=p.getState(),a=p.getStateUsed();
 Prior z{b.first,b.second,a.first,a.second,p.getWinSizes(),p.getAdaptRateWeight(),p.getAdaptRateOffset(false),p.getAdaptRateOffset(true)};
 if(raw!=z.row())std::abort();
 static std::FILE*f=std::fopen("base.data","wb");
 if(!f||std::fwrite(&z,sizeof z,1,f)!=1)std::abort();
}
}
