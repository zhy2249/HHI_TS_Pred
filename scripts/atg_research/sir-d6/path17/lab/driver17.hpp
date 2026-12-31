#pragma once
#include "small17.hpp"
#include "input16.hpp"
namespace route17{
struct Tape:run16::Tape{
 template<int M,bool Mean>inline int predict(pack17::Engine<M,Mean>&p,Event e,const Side&s,size_t n)const{
  if(e.role!=37){
   p.amount=score(0,n,st2::family[e.c],e.role);
   e.r=prior16::predict(e.u,p.amount);
  }
  return p.query(e,s);
 }
 using run16::Tape::predict;
};
}
