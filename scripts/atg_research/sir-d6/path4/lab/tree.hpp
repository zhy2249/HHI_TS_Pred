#pragma once
#include "phase4.hpp"
namespace ph4 {
using namespace marks;
constexpr int N=4;
struct P{int g=0,n=0;};
struct Point{int x,y,s;};
struct Message{
 float all=0,early=0,internal=0,highest=0;
 int from=-2,polarity=0,good=0,k=0;
};
struct Coherent{
 int tag=0;
 struct Site{int tag=0,value=0,slot=0;};
 Site plane[132][132]{};
 P state[N]{};
 void start(int id){if(id!=tag){tag=id;fill_n(state,N,P{});}}
 static int d(int x,int y){return !x?0:!y?1:x==y?2:3;}
 inline Site get(int x,int y)const{return plane[y+2][x+2];}
 void put(int x,int y,int slot,int sign){plane[y+2][x+2]={tag,sign,slot};}
 Message predict(int x,int y,int slot,int ridge,int prior,bool fixed)const{
  Message r;
  for(int v=-1;v<=1;v++)for(int u=-1;u<=1;u++)if(u||v){
   auto s=get(x+u,y+v);if(s.tag!=tag)continue;
   auto ctx=state[d(u,v)];if(!ctx.n)continue;
   float a=ctx.g/(float(ctx.n)+ridge);
   if(fixed){
    int z=ctx.n+ridge,l=31-__builtin_clz(z);
    a=float(ctx.g)*(3.f/(4<<l));
   }
   if(s.slot>=prior){
    if(abs(a)>abs(r.internal)){r.from=s.slot-prior;r.internal=a;}
   }else r.early+=s.value*a;
   if(abs(a)>abs(r.highest))r.highest=a*s.value;
   r.all+=a*s.value;r.k++;
  }
  return r;
 }
 void after(int x,int y,int slot,int s){
  for(int v=-1;v<=1;v++)for(int u=-1;u<=1;u++)if(u||v){
   auto f=get(x+u,y+v);if(f.tag!=tag||f.slot>=slot)continue;
   auto&c=state[d(u,v)];
   c.g+=s*f.value;c.n++;
  }
 }
};
}

