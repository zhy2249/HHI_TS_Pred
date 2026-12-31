#pragma once
#include "E101/Transfer.h"
namespace e101 {
struct Cell{
 int b=0,w=0,s=0;
 int ax=0,bx=0,cx=0;
 unsigned n=0;
};
struct Adaptive {
 Cell state[20]{};
 static inline int floorShift(int x,int k){return x>=0?x>>k:-1-((-1-x)>>k);}
 static inline int feat(int d,unsigned t){
   return t==4 ? 16*((d>0)-(d<0)) : std::clamp(d,-24,24);
 }
 static inline int norm(int v){return floorShift(v+8192,14);}
 static inline unsigned action(int r,int score){
   int s=std::clamp(score,-96,96);
   return move(move(unsigned(r),s,17),s,17);
 }
 unsigned query(int g,int d,int r,unsigned t)const{
   if(t==0)return action(r,d);
   const auto &a=state[g];int x=feat(d,t);
   int dx=a.b+floorShift(x*a.w,4)+(t==3?(r>=256?a.s:-a.s):0);
   if(t==5)dx+=a.b;
   return action(r,d+norm(dx));
 }
 void commit(int g,int d,int r,unsigned q,int y,unsigned t){
   if(t==0)return;
   auto &a=state[g];
   int e=1024*y-int(2*q)-1, v=feat(d,t);
   a.ax+=e;
   a.bx+=floorShift(v*e,4);
   a.cx+=(r>=256?e:-e);
   ++a.n;
   unsigned k=t==1?0:(t==6?5:3);
   if(a.n==(1u<<k)){
      a.n=0;
      a.b+=a.ax-floorShift(a.b,12-k);
      a.w+=a.bx-floorShift(a.w,12-k);
      a.s+=a.cx-floorShift(a.s,12-k);
      a.ax=a.bx=a.cx=0;
   }
 }
};
}
