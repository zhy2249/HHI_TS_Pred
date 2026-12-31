#pragma once
#include "N1Odds.h"
template<bool Count>
inline unsigned evaluate(const Input&v,unsigned c,unsigned r,unsigned& tests){
  if(!(v.mode&(v.active|32u)))return r;
  v.x[0]=uint8_t(c);v.x[1]=uint8_t(r>>1);
  const unsigned f=(c>=10)+(c>=16)+(c>=21);
  const auto &entry=entries[v.mode*4+f];
  const Branch* p=nodes+entry.start;
  int delta=0;
  for(unsigned k=0;k<entry.trees;k++){
    const Branch *q=p+1;
    while(q->index!=255){
      unsigned val=v.x[q->index&127];
      bool yes=(q->index&128)?val==q->cut:val<=q->cut;
      q+=yes?1:q->offset;
      if constexpr(Count)++tests;
    }
    delta+=int(q->offset)-128;
    p+=p->offset;
  }
  return oddsRow(r,std::clamp(delta+194,0,384)>>2);
}
unsigned predict(const Input&v,unsigned c,unsigned r){
  unsigned ignored=0;
  return evaluate<false>(v,c,r,ignored);
}
