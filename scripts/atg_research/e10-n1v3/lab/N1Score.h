#pragma once
#include "N1Odds.h"
// Pack each node into a single integer literal to bound compiler memory.
using Split=uint32_t;
struct Lut { uint8_t feature[6],cut[6]; int8_t score[64]; };
struct Head { uint32_t first,size; };
static_assert(sizeof(Split)==4 && sizeof(Lut)==76 && sizeof(Head)==8);
#include "N1Models.inl"
template<bool Report> inline unsigned evaluate(unsigned mode,unsigned kind,const uint8_t* x,unsigned raw,unsigned& checks,unsigned& reads) {
 const Head &h=bank[(mode-1)*4+kind];
 if(!h.size)return raw;
 int sum=0;
 if constexpr(Report)reads=h.size;
 if(mode<=32){
   for(unsigned j=0;j<h.size;j++){
     const Split* p=nodes+roots[h.first+j];
     while((*p&255u)!=255u){
       const unsigned node=*p;
       p+=x[node&255u]<=((node>>8)&255u) ? 1u:node>>16;
       if constexpr(Report)++checks;
     }
     sum+=int(*p>>16)-32768;
   }
   return oddsRow(raw,std::clamp(sum+776,0,1536)>>4);
 }
 if constexpr(Report)checks=h.size*6;
 for(unsigned j=0;j<h.size;j++){
   const Lut &a=tables[h.first+j];
   // Every address comes from the current event. No inter-table feedback.
   const auto& i=a.feature;const auto&t=a.cut;
   unsigned z=unsigned(x[i[0]]<=t[0]) | (unsigned(x[i[1]]<=t[1])<<1)
      | (unsigned(x[i[2]]<=t[2])<<2) | (unsigned(x[i[3]]<=t[3])<<3)
      | (unsigned(x[i[4]]<=t[4])<<4) | (unsigned(x[i[5]]<=t[5])<<5);
   sum+=a.score[z];
 }
 return oddsRow(raw,std::clamp(sum+97,0,192)>>1);
}
inline unsigned head(unsigned c) {return (c>=10)+(c>=16)+(c>=21);}
inline bool applies(unsigned mode, unsigned valid){
 return mode && (((mode-1)%32+1)&(valid|32u));
}
unsigned predict(const Input&v,unsigned c,unsigned r){
 if(!applies(v.mode,v.active))return r;
 v.x[0]=uint8_t(c);v.x[1]=uint8_t(r>>1);
 unsigned a=0,b=0;
 return evaluate<false>(v.mode,head(c),v.x,r,a,b);
}
