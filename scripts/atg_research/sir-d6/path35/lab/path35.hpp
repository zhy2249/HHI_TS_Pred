#pragma once
#include "key30.hpp"
namespace batch35{
struct Plan{int score,common,end,banks;};
constexpr Plan plans[]={
 {0,0,0,4},{1,0,0,4},{2,0,0,4},
 {0,0,1,4},{1,1,1,4},{2,1,1,4},
 {1,1,0,4},{1,1,2,4},{1,1,3,4},
 {0,0,0,8},{1,1,1,8},{2,1,1,8},{1,1,0,8},{2,1,0,8},
 {2,1,2,8},{1,1,2,8},{1,0,1,4},{1,0,2,4}
};
static inline bool hold(int schedule,int stage,bool y){
 if(!schedule||!y||stage>=7)return false;
 return schedule==1||stage>=schedule-1;
}
static inline void geometric(delta30::Key&k,int x,int y,int u,int v,int n,int level,int quality,int mode,int w,int h,int plane,int edge){
 int r=x+y;
 k.v[2]=64+delta30::Key::code(3+x-u,3+y-v);
 k.v[3]=64+16*std::min(3,std::max(0,r-1)/2)+4*std::min(3,n);
 k.v[4]=quality;
 k.v[5]=delta30::Key::code((u+v)>>1,r>>1);
 k.v[6]=std::min(15,w+h)*4+std::min(3,mode);
 k.v[7]=16*std::min(3,plane)+4*std::min(3,edge)+int(x==0)+2*int(y==0);
 k.v[8]=int(x==0)+2*int(y==0);
 k.v[9]=level;
}
static inline void stage(delta30::Key&k,int common){
 if(k.v[0]>=64)k.v[3]=(k.v[3]&~3u)+(common?k.v[8]:std::min(3,int(k.v[9])));
}
}
