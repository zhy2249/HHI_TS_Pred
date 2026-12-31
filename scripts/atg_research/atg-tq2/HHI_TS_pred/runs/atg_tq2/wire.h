#pragma once
#include "engine.h"
#include <cstdlib>
#include <cstdio>
namespace tq2 {
inline thread_local int profile=0;
inline thread_local Point a{};
inline thread_local Past past{};
inline thread_local Shelf extra{};
inline thread_local Region node{};
inline void reset(){a={};past={};extra={};node={};}
inline void select(unsigned marker){
  if(marker==0xD381||marker==0xD382){profile=(marker==0xD381?257:258);fprintf(stderr,"TQ2-U32 SPS %04X\n",marker);return;}
  if(marker!=0xD27F&&marker!=0xD27C&&marker!=0xD278&&marker!=0xD203&&marker!=0xD207)
      throw std::runtime_error("unrecognized TQ2 identifier");
  profile=int(marker&255);
  fprintf(stderr,"TQ2-E32 SPS %04X\n",marker);
}
inline const Book& get(){
 static const Book b=[](){Book z;z.load("envelope");return z;}();return b;
}
inline FILE* track(){
 static FILE*fp=std::getenv("TQ_TRACE")?std::fopen("live.dat","wb"):nullptr;return fp;
}
inline int ask(int id,int old,int rate,int weight){
 int t=task(id);
 if(t<0||!profile)return old;
 a.c=id;a.r=old;a.rate=rate;a.weight=weight;
 Feature z=describe(a,node,extra,past,t);
 if(auto f=track()){
    int header[2]={id,old};fwrite(header,8,1,f);fwrite(z.data(),sizeof(z),1,f);
 }
 if(profile>=256){
    static const Bank u=[](){Bank b;b.load("joint/0_12.tq");return b;}();
    static const Bank coarse=[](){Bank b;b.load("joint/1_12.tq");return b;}();
    z[86]=t;if(t==1)z[1]=511-z[1];
    int d=(profile==257?u:coarse).score(z);return Book::row(old,t==1?-d:d);
 }
 if(!(profile>>t&1))return old;
 return Book::row(old,get().b[t].score(z));
}
inline void commit(int id,int old,int v){
 int t=task(id);if(t>=0&&profile)past.add(t,old,v);
}
}
