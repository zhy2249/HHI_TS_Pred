#pragma once
#include "NXOdds.h"
struct Split { uint8_t feature,cut; uint16_t next; };
struct Lut { uint8_t feature[6],cut[6]; int8_t score[64]; };
struct Head { uint32_t first,size; };
static_assert(sizeof(Split)==4 && sizeof(Lut)==76 && sizeof(Head)==8);
#include "N4Models.inl"
template<bool Report> inline unsigned evaluate(unsigned mode,unsigned kind,const uint8_t* x,unsigned raw,unsigned& checks,unsigned& reads) {
 const Head &h=bank[(mode-1)*3+kind];
 if(!h.size)return raw;
 int sum=0;
 if constexpr(Report)reads=h.size;
 if(mode<=32){
   for(unsigned j=0;j<h.size;j++){
     const Split* p=nodes+roots[h.first+j];
     while(p->feature!=255){
       p+=x[p->feature]<=p->cut ? 1:p->next;
       if constexpr(Report)++checks;
     }
     sum+=int(p->next)-32768;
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
inline unsigned score(const Input& v,unsigned raw){
 unsigned a=0,b=0;
 return evaluate<false>(v.mode,v.kind,v.x,raw,a,b);
}
