#pragma once
#include "packed14.hpp"
namespace pulse11{
using namespace edge7;
template<bool Lite,int Flags=0> struct Decoder: Forecast11<Lite,!(Flags&DropBank),1,2,Flags>{
 using Engine=Forecast11<Lite,!(Flags&DropBank),1,2,Flags>;
 using Inner=DirectEngine<Lite,false,!(Flags&DropBank),Flags>;
 void prepare(const string&root,uint64_t base=0,uint64_t edge=0,uint64_t route=0,uint64_t online=0){
  Engine::boot(root,base,edge,route);
  this->adapt.load(root+(Lite?"/path11/work/B10_8.dat":"/path11/work/S00_8.dat"),online);
 }
 void enter(const Spot&v){Inner::begin(v);}
};
using Large=Decoder<false>;
using Light=Decoder<true>;
}
