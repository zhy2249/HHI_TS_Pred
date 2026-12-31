#pragma once
#include "NXOdds.h"
struct Branch {uint8_t cut,index,offset;};
struct Bank {uint32_t start,trees;};
static_assert(sizeof(Branch)==3 && sizeof(Bank)==8);
#include "NXForest.inl"
inline unsigned bankcode(unsigned task,unsigned m,unsigned k){
 if(task==3){
  if(k==3)return (m==33||m==34)?315:0;
  if(m==33)return 0;
  if(m==34)m=15;
 }
 return task*100+m;
}
template<bool Count> inline unsigned evaluate(unsigned task,unsigned m,unsigned k,unsigned active,
                                             const uint8_t*x,unsigned r,unsigned&checks,unsigned&leaves){
 const unsigned tag=bankcode(task,m,k);
 if(!tag||!((tag%100)&(active|32u)))return r;
 const auto &entry=entries[tag*4+k];
 const Branch *p=nodes+entry.start;
 int d=0;
 if constexpr(Count)leaves+=entry.trees;
 for(unsigned i=0;i<entry.trees;i++){
   auto *q=p+1;
   while(q->index!=255){
     unsigned val=x[q->index&127];
     bool yes=(q->index&128)?val==q->cut:val<=q->cut;
     q+=yes?1:q->offset;
     if constexpr(Count)++checks;
   }
   d+=int(q->offset)-128;p+=p->offset;
 }
 return oddsRow(r,std::clamp(194+d,0,384)>>2);
}
inline unsigned score(const Input&v,unsigned raw){
 unsigned dummy=0;
 unsigned m=v.family==3&&v.gt?v.gt:v.mask;
 return evaluate<false>(v.family,m,v.kind,v.available,v.x,raw,dummy,dummy);
}
