#pragma once
#include "fusion7.hpp"
namespace path8{
using namespace edge7;
using namespace d6;
constexpr int Key=22,Cells=6,N=Key*Cells,Roles=50;
inline int get8(const Atom&q,int i,const Event&e){
 if(i<12)return q.key[i];
 switch(i){
  case 12:return q.id&63;
  case 13:return q.band;
  case 14:return q.grade;
  case 15:return e.u/8;
  case 16:return (q.key[2]&56)+(q.key[8]&7);
  case 17:return (q.key[6]&56)+(q.key[7]&7);
  case 18:return 4*min(15,int(q.band))+min(3,int(q.grade)/4);
  case 19:return 8*(int(q.grade)&7)+(min(15,int(q.band))>>1);
  case 20:return e.earlier;
  default:return 0;
 }
}
inline int compact(int u,int l){
 switch(l){
  case 0:return (u>>5)*2+((u>>2)&1);
  case 1:return u&7;
  case 2:return u>>3;
  case 3:return (u>>4)*4+((u>>1)&3);
  case 4:return u&15;
  default:return u;
 }
}
inline int slots(int l){constexpr int f[]={4,8,8,16,16,64};return f[l];}
constexpr int low[6]={0,4,12,20,36,52},all=116;
struct Cell{
 int8_t s=0;
 inline void put(int d){
  int x=s;
  s=int8_t(clamp(x+fix3::roundi(d-x,7),-127,127));
 }
};
struct Pulse{
 int8_t step=0;
 void reset(){step=0;}
 int i=0;
};
inline int target(const Atom&q,int t,bool group){return group&&q.kind==1?49:t;}
inline int innovation(int row,int y){return (y<<10)-(row==512?512:2*row+1);}
struct Meter{
 double g=0,h=0;uint32_t n=0;
};
struct Linear{
 Cell cell[Roles][Key*all]{};
 Meter loss[Roles][N]{};
 int n=0,total=0,ps=0;
 void reset(){for(auto&row:cell)fill_n(row,Key*all,Cell{});}
 void pulse(const int*key,int role,int d,int h,int length){
  auto&bias=cell[role];auto&cost=loss[role];
  total+=length;ps+=length>1;n++;
  for(int i=0;i<Key;i++){
   int u=key[i];assert(u>=0&&u<64);
   for(int k=0;k<(i==21?1:Cells);k++){
    int z=i*all+low[k]+compact(u,k);
    auto&c=bias[z];auto&b=cost[i*Cells+k];
    b.g+=int64_t(d)*c.s;b.h+=int64_t(h)*c.s*c.s;b.n+=c.s!=0;
    c.put(d);
   }
  }
 }
};
}
