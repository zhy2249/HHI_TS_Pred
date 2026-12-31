#pragma once
#include "N1Odds.h"
struct T8 {uint8_t index[6],cut[6];int8_t values[64];};
struct T4 {uint8_t index[6],cut[6],values[32];};
struct Head {uint32_t first;uint8_t size,e0,e1,e2;};
static_assert(sizeof(T8)==76 && sizeof(T4)==44 && sizeof(Head)==8);
#include "N1Models.inl"
template<class T> inline unsigned address(const T&a,const uint8_t*x){
 const auto &v=a.index,&t=a.cut;
 return unsigned(x[v[0]]<=t[0])|(unsigned(x[v[1]]<=t[1])<<1)|
        (unsigned(x[v[2]]<=t[2])<<2)|(unsigned(x[v[3]]<=t[3])<<3)|
        (unsigned(x[v[4]]<=t[4])<<4)|(unsigned(x[v[5]]<=t[5])<<5);
}
inline unsigned head(unsigned c){return (c>=10)+(c>=16)+(c>=21);}
template<bool report> inline unsigned evaluate(unsigned id,unsigned kind,const uint8_t*x,unsigned raw,unsigned &checks,unsigned &reads){
 if(!id)return raw;
 const auto &h=heads[4*id+kind];
 if(!h.size)return raw;
 if constexpr(report)reads=h.size;
 const unsigned type=kind?1:id/100;
 int d=0;
 if(type==5){
  for(unsigned j=0;j<h.size;++j){
   const uint32_t *p=forest+trees[h.first+j];
   while((*p&255)!=255){
    const unsigned r=*p;
    p+=x[r&255]<=((r>>8)&255) ? 1u:r>>16;
    if constexpr(report)++checks;
   }
   d+=int(*p>>16)-32768;
  }
  return oddsRow(raw,std::clamp(776+d,0,1536)>>4);
 }
 if constexpr(report)checks=h.size*6;
 if(type==1||type==6){
  for(unsigned j=0;j<h.size;++j){
    const auto &a=t8[h.first+j];d+=a.values[address(a,x)];
  }
 }else{
  for(unsigned j=0;j<h.size;++j){
    const auto &a=t4[h.first+j];const unsigned z=address(a,x);
    const int v=(a.values[z>>1]>>((z&1)*4))&15;
    const unsigned shift=unsigned(j>=h.e0)+unsigned(j>=h.e1)+unsigned(j>=h.e2);
    d+=((v^8)-8)*int(1u<<shift);
  }
 }
 return oddsRow(raw,std::clamp(97+d,0,192)>>1);
}
unsigned predict(const Input&v,unsigned c,unsigned r){
 v.x[0]=uint8_t(c);v.x[1]=uint8_t(r>>1);
 unsigned a=0,b=0;
 return evaluate<false>(v.experiment,head(c),v.x,r,a,b);
}
