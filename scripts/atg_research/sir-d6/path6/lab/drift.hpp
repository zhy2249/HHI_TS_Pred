#pragma once
#include "word.hpp"
namespace d6{
struct Scheme{
 const char*tag;int clock,den,loss,pack,bits,addr,base,output;
};
constexpr Scheme channels[]={
 {"A",10,9,0,0,15,1362,0,0},
 {"B",10,9,1,0,15,1362,0,0},{"C",10,9,1,0,15,1362,1,0},
 {"D",10,9,1,0,15,1362,2,0},{"Next",10,9,1,0,15,1362,1,1},
 {"F",10,9,1,0,15,1362,1,2},{"G",10,9,1,0,15,1362,1,3},
 {"U",10,9,1,3,12,1362,1,0},{"V",10,9,1,4,11,1362,1,0},
 {"K8",10,9,1,5,7,1362,1,0},{"K10",10,9,1,5,9,1362,1,0},
 {"D8",9,9,1,4,7,1362,1,0},{"D10",9,9,1,4,9,1362,1,0},{"D12",9,9,1,4,11,1362,1,0},
 {"K64",10,9,1,0,15,64,1,0},{"K128",10,9,1,0,15,128,1,0},{"K256",10,9,1,0,15,256,1,0},
 {"D128",10,9,1,4,11,128,1,0},{"D256",10,9,1,4,11,256,1,0},
 {"L256",10,9,1,4,11,256,1,4},{"L512",10,9,1,4,11,512,1,4},
 {"Plain",10,9,1,0,15,1362,1,5},{"Late",10,9,1,0,15,1362,1,6}};
struct State6{
 int16_t val[1362]{};
 uint16_t key[1362]{};
 void clear(){fill_n(val,1362,0);fill_n(key,1362,0);}
 inline int call(const Scheme&c,int id,int u,int m,int q){
  int ix=id;
  if(c.addr<1362){
   ix=c.output==4?int(uint32_t(id)*0x9e3779b9u>>unsigned(32-__builtin_ctz(c.addr))):id&(c.addr-1);
   if(key[ix]!=id){val[ix]=0;key[ix]=id;}
  }
  int x=val[ix],z=c.base==1?u:c.base==2?m:q;
  int e=min(z,511-z),limit=min(24,(e+3)/4);
  int gain=c.loss?max(0,7-len(e)):0;
  int delta=clamp(fix3::roundi(x,c.den+gain-c.pack),-limit,limit);
  int out=clamp(q-delta,0,511);
  int diff=(c.output==5?q:out)-u;
  int update=fix3::roundi((diff*(1<<(c.clock-c.pack)))-x,c.clock);
  int cap=(1<<c.bits)-1;
  val[ix]=clamp(x+update,-cap,cap);
  return out;
 }
};
}
