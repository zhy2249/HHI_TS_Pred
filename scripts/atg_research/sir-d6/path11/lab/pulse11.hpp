#pragma once
#include "fused_core.hpp"
namespace pulse11{
using namespace edge7;
template<bool Lite> struct Decoder: Forecast11<Lite,!Lite,1,2>{
 using Engine=Forecast11<Lite,!Lite,1,2>;
 using Inner=DirectEngine<Lite,false,!Lite>;
 void prepare(const string&root,uint64_t base=0,uint64_t edge=0,uint64_t route=0,uint64_t online=0){
  Engine::boot(root,base,edge,route);
  this->adapt.load(root+(Lite?"/path11/work/B10_8.dat":"/path11/work/S00_8.dat"),online);
 }
 void enter(const Spot&v){Inner::begin(v);}
};
using Large=Decoder<false>;
using Light=Decoder<true>;
}
