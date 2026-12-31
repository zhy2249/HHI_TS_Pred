#include "BinDecoder.h"
#include "route33.hpp"
#include <cstdio>
struct Marker {
 struct {unsigned kind;} a{};
 unsigned marker=0;
 static unsigned add(unsigned k,unsigned g,unsigned c){return 0x90000000u + (k<<20)+(g<<12)+c;}
 unsigned nj3(unsigned a,unsigned,unsigned c,unsigned,int)const{return add(3,a,c);}
 unsigned njThirty(unsigned a,unsigned c,unsigned,int)const{return add(2,a,c);}
 unsigned qTwo(unsigned a,unsigned c,unsigned,int)const{return add(4,a,c);}
 unsigned additive(unsigned a,unsigned c,unsigned,int)const{return add(1,a,c);}
};
int main(){
 Marker state;uint64_t trials=0,identity=0;
 for(unsigned c=0;c<1362;c++)for(unsigned status=0;status<65536;status++){
  state.a.kind=status;unsigned role=0,fast=0;
  unsigned g=e10::families[c];
  int level=std::clamp(int(status)-1,0,3);
  auto item=e10::fd2::partid(c,level);unsigned selected=e10::familyRoute[567][item];
  static constexpr uint8_t rem[20]={0,0,0,0,0,0,0,28,29,0,0,30,31,0,0,32,33,34,35,36};
  unsigned old=item==20?(g==6||g==14?20+e10::qTwoTask(g,c):rem[g]):item;
  unsigned z=0x80008000;
  if(selected==1&&e10::useFrozen(567,g)){
   if(g==6||g==14){auto sub=e10::qTwoTask(g,c);unsigned which=e10::taskBank[61][sub];z=state.qTwo(4*which+(sub&3),c,0,0);}
   else z=state.additive(g,c,0,0);
  }else if(selected==2)z=state.njThirty(item,c,0,0);
  else if(selected>2){int sub=item<7?item-4:item<10?item-7:item<13?item-10:item<17?item-13:item-17;z=state.nj3(4*selected+sub,g,c,0,0);}
  unsigned x=choice33::score(state,c,0,0,role);
  unsigned y=choice33::byRange(state,c,0,0,fast);
  if(z!=x||x!=y||role!=fast||old!=role){std::fprintf(stderr,"route %u %u %u %u %u\n",c,status,g,old,role);return 1;}
  identity=identity*65599+x+role;trials++;
 }
 printf("%llu %llu\n",(unsigned long long)trials,(unsigned long long)identity);
}
