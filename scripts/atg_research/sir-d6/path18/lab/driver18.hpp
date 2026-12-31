#pragma once
#include "driver17.hpp"
#include "run18.hpp"
#include "input16.hpp"
namespace route18{
struct Tape:route17::Tape{
 template<bool V,int S,bool Mean>inline int predict(direct18::Engine<V,S,Mean>&p,Event e,const Side&s,size_t n)const{
  if(e.role!=37){
   p.amount=score(0,n,st2::family[e.c],e.role);
   e.r=prior16::predict(e.u,p.amount);
  }
  return p.query(e,s);
 }
 using route17::Tape::predict;
};
}
