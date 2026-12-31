#pragma once
#include "driver18.hpp"
#include "route19.hpp"
#include "run18.hpp"
#include "input16.hpp"
namespace control19{
struct Tape:route18::Tape{
 inline int predict(path19::Light&p,Event e,const Side&s,size_t n)const{
  if(e.role!=37){
   p.amount=score(0,n,st2::family[e.c],e.role);
   e.r=prior16::predict(e.u,p.amount);
  }
  return p.query(e,s);
 }
 using route18::Tape::predict;
};
}
