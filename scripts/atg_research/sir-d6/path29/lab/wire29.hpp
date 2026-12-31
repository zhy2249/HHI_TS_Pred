#pragma once
#include "merge29.hpp"
namespace wire29{
template<int L,bool Decay>struct Reader {
 using Model=compact29::Forecaster<L,6,Decay>;
 using Aux=typename Model::Rates;
 step28::Table<160,8,true> fixed;
 Aux rates[37];
 void load(const std::string&file,uint64_t check){
  static_assert(sizeof(fixed)==9042&&sizeof(Aux)==16*L*(1+Decay));
  std::ifstream in(file,std::ios::binary);
  in.read((char*)&fixed,sizeof fixed);in.read((char*)rates,sizeof rates);
  if(!in||in.peek()!=EOF)throw std::runtime_error("D6-29 length mismatch");
  uint64_t key=0;
  for(size_t j=0;j<sizeof fixed;j++)key=key*65599+((const uint8_t*)&fixed)[j];
  for(size_t j=0;j<sizeof rates;j++)key=key*65599+((const uint8_t*)rates)[j];
  if(key!=check)throw std::runtime_error("D6-29 weight mismatch");
  for(auto c:fixed.slot)if(c>=160)throw std::runtime_error("D6-29 slot");
 }
};
template<int L,bool Decay>struct Wrapper{
 Reader<L,Decay> weights;
 using State=typename Reader<L,Decay>::Model;
 State memory;
 typename State::Temporary temp;
 int amount=0,secondary=0,id=-1,role=-1;
 void reset(){memory.reset();id=-1;}
 template<class E,class S>inline unsigned query(const E&e,const S&){
  if(e.role==37){id=-1;return 512;}
  id=e.c;role=e.role;
  return memory.predict(temp,role,weights.rates[role],weights.fixed.get(id),e.u,amount,secondary,e.extra.quality,e.lw,e.lh,e.depth);
 }
 void commit(int y){if(id>=0)memory.commit(temp,role,weights.fixed.get(id),y,amount);}
};
}
