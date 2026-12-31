#pragma once
#include "base4.hpp"
inline int low4(int x){return min(3,len(abs(x)));}
constexpr int V4=24;
const char*title4[V4]={"context","probability","plane","shape","choice","idx","skew","history","line","quality","unit","step","sector","corr","time","agree","past","sum","band","run","phase","side","other","plain"};
inline void slots4(int*q,const Event&t,const Side&s,const Atom&x,int pred){
 int k=0,a=x.r==512?256:x.r,u=t.u,h=pred==512?256:pred;
 int z=h-u,p=h-a;
 q[k++]=x.id;q[k++]=a/16;q[k++]=t.plane;q[k++]=x.key[1];q[k++]=x.key[2];
 q[k++]=16*(t.skip&1)+8*(t.merge&1)+min(7,int(t.mode));
 q[k++]=pack((p>=0?4:0)+low4(p),(z>=0?4:0)+low4(z));
 q[k++]=pack(t.word&7,t.earlier&7);
 q[k++]=x.key[6];q[k++]=x.key[0];q[k++]=x.key[7];q[k++]=x.key[8];q[k++]=x.key[9];
 q[k++]=pack(logbin(abs(p)),logbin(abs(z)));q[k++]=x.key[4];
 q[k++]=pack(h/64,u/64);q[k++]=t.earlier;q[k++]=x.key[10];q[k++]=x.key[11];
 q[k++]=x.key[5];q[k++]=x.key[3];q[k++]=t.extra.sp;q[k++]=t.extra.fr;q[k++]=0;
 assert(k==V4);for(int i=0;i<k;i++)assert(q[i]>=0&&q[i]<(i==0?Events:64));
}

