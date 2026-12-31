#pragma once
#include "flows17.hpp"
using namespace studio17;
struct Measure{
 int v=510;long long n=0,total=0;double cost=0,first=0,ep=0;uint64_t digest=0;
 inline void flush(){total+=((n+16)>>3)*8;n=0;v=510;}
 inline void post(int q,int y,bool init,bool bypass){
  digest=digest*11400714819323198485ULL+q;double w=price[q][y];cost+=w;if(init)first+=w;if(bypass)ep+=w;
  if(q==512){n++;return;}
  int l=1+((v*min(q,511-q))>>9),z;
  if((q>>8)==y){v-=l;z=v<256;}else{v=l;z=min(6,8-(31-__builtin_clz(unsigned(v))));}
  n+=z;v<<=z;
 }
};
