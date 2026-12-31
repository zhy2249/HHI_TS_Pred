#pragma once
#include "reader34.hpp"
#include "path35.hpp"
namespace batch35{
template<int N>struct Run{
 using Reader=fieldwire::Reader<N,4,0>;using State=typename Reader::Model;
 Reader weights;
 State memory;
 typename State::Temporary temp;
 int amount=0,secondary=0,id=-1,role=-1,k=-1,A=0,C=0;
 Plan settings{};
 delta30::Key key{};
 __m128i old{};
 void reset(){memory.reset();id=-1;A=C=0;}
 template<class E,class S>inline int query(const E&e,const S&s){
  if(e.role==37){id=-1;return 512;}
  id=e.c;role=e.role;
  k=-1;
  if(fieldwire::coeff(role)){
   auto*t=s.val;k=t[12];
   if(k==1){A=amount;C=secondary;}
   if(settings.score&&k>0){
    amount=settings.score==1?A:0;secondary=settings.score==1?C:0;
   }
   key.coefficient(t[2],t[3],t[6],t[7],t[8],k,t[14],t[15]);
   geometric(key,t[2],t[3],t[4],t[5],t[8],k,e.extra.quality,e.mode,e.lw,e.lh,e.plane,t[13]);
   stage(key,settings.common);
  }else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
  old=memory.h.h[0];
  return memory.template predict<1>(temp,role,weights,id,key,e.u,amount,secondary,e.extra.quality,e.lw,e.lh,e.depth);
 }
 inline void commit(int y){
  if(id<0)return;
  memory.commit(temp,role,weights.fixed.get(id),y,amount);
  if(k>=0&&hold(settings.end,k,y))memory.h.h[0]=old;
 }
};
}
