#pragma once
#include "route24.hpp"
namespace plane24{
using namespace std;
constexpr int blocks=8,Dim=blocks*16;
inline int level(int s){return (s>0)-(s<0);}
inline int shrink(int s){return clamp(s,-127,127);}
inline void describe(int u,int s,int t,int *v){
 v[0]=64;
 v[1]=shrink(s);
 v[2]=(u>>1)-128;
 v[3]=shrink(t);
 v[4]=abs(v[1]);
 v[5]=clamp(v[1]*v[2]/64,-127,127);
 v[6]=int(((512-abs(2*u-511))*v[1]+128)>>8);
 v[6]=shrink(v[6]);
 v[7]=level(s)*16;
}
}
