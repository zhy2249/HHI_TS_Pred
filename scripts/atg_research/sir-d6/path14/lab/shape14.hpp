#pragma once
#include "direct14.hpp"
#include "blend13.hpp"
namespace prism13{
using namespace extension12;
template<bool History,int Flags=0>struct Engine:extension12::Predictor<false,Flags>{
 blend13::Decoder<256,History?2:0> mixer;
 using Parent=extension12::Predictor<false,Flags>;
 void prepare(const std::string&root,uint64_t base=0,uint64_t edge=0,uint64_t route=0,uint64_t online=0,uint64_t coefficient=0){
  Parent::prepare(root,base,edge,route,online);
  mixer.model.read(root+(History?"/path13/work/atom13.dat":"/path13/work/atom3.dat"),coefficient);
 }
 inline void reset(){Parent::reset();mixer.reset();}
 inline int query(const Event&e,const Side&s){
  int q=Parent::query(e,s);if(e.role==37||Flags&edge7::DropFinal)return q;
  if constexpr(Flags&16384)return addr14::direct(mixer.model.atom[mixer.model.map[e.c]],e.u,e.r,this->row,this->record,q,this->stage,this->filter.shift,blend13::inv[std::min(int(e.u),511-int(e.u))],fix3::scaleof(e.u));
  return mixer.query({e.u,e.r,this->row,this->record,q,this->stage,this->filter.shift,fix3::scaleof(e.u),e.role,e.c});
 }
 inline void commit(int y){
  if constexpr(History)if(this->role<37)mixer.commit(y);
  Parent::commit(y);
 }
};
using Strong=Engine<true>;using Compact=Engine<false>;
}
