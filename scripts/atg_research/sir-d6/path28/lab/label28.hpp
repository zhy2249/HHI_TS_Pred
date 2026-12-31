#pragma once
#include "ref27.hpp"
namespace quick28{
using namespace dwell27;
constexpr int Slots=384,Ch=16,Base=8;
inline void send28(string tag,string text){p5::save5("path28/tables/"+tag+".csv",text.data(),text.size());}
struct Signal{
 int16_t x[Base],context,id,role,k;
 void make(const Reference&r,const Event&e,const Side&s){
  context=e.c;id=r.token&511;role=e.role;k=r.hist.level?r.hist.part:8;
  x[0]=64;x[1]=r.amount;x[2]=r.secondary;x[3]=(int(e.u)>>1)-128;
  x[4]=int(e.extra.quality)-32;
  x[5]=(int(e.lw)+e.lh-8)*8;
  x[6]=(int(e.lw)-e.lh)*8;
  x[7]=(int(e.depth)-3)*16;
 }
};
}
