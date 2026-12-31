#pragma once
#include "compact.h"
namespace tq2 {
inline thread_local int profile=0;
inline thread_local Point a{};
inline thread_local Past past{};
inline thread_local Shelf extra{};
inline thread_local Region node{};
inline thread_local Compact<32> high;
inline thread_local Compact<8> small;
inline void enter(){past.enter();high.fresh();small.fresh();}
inline void reset(){a={};past={};extra={};node={};enter();}
inline void select(unsigned marker){
  if(marker!=0xD391&&marker!=0xD381&&marker!=0xD398)throw std::runtime_error("unrecognized TQ2 identity");
  if(marker!=unsigned(profile)){
    if(marker==0xD398){small={};small.load("headgrid4.bin");}
    else{high={};high.load(marker==0xD391?"grid4.bin":"joint/0_12.tq",marker==0xD381);}
  }
  profile=int(marker);
  fprintf(stderr,"TQ2-compact SPS %04X\n",marker);
}
inline int ask(int id,int old,int rate,int weight){
 int t=task(id);
 if(t<0||!profile||(profile==0xd398&&t>=4))return old;
 a.c=id;a.r=old;a.rate=rate;a.weight=weight;
 auto z=describe(a,node,extra,past,t);
 z[86]=t;
 if(t==1)z[1]=511-z[1];
 int d=profile==0xd398?small.score(z,t):high.score(z,t);
 return Book::row(old,t==1?-d:d);
}
inline void commit(int id,int old,int v){
 int t=task(id);if(t>=0&&profile&&(t<4||profile!=0xd398))past.add(t,old,v);
}
}
