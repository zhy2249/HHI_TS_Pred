#pragma once
#include "key30.hpp"
namespace orbit34 {
using delta30::Key;
inline int zone(int x,int y,int u,int v){return Key::code(x-u+3,y-v+3);}
inline void describe(Key&k,int x,int y,int u,int v,int n,int level){
 k.v[4]=zone(x,y,u,v);
 k.v[5]=std::min(3,std::max(0,x+y-1)/2)*16+4*std::min(3,n)+std::min(3,level);
 k.v[6]=8*std::min(7,n)+4*(level!=0)+std::min(3,(x+y)>>1);
 k.v[7]=32*(level!=0)+8*std::min(3,std::min(std::max(x-u+1,0),std::max(y-v+1,0)))+std::clamp(3+x-u-y+v,0,7);
 k.v[8]=8*std::min(7,x)+std::min(7,y);
 k.v[9]=32*(level!=0)+8*std::min(3,std::max(0,x-u+1))+std::clamp(y-v+3,0,7);
}
inline void map(Key&k,int mode){
 if(k.v[0]<64){k.v[4]=0;return;}
 int r=k.v[4];
 if(mode==1||mode==2||mode==3)k.v[2]=64+r;
 if(mode==2)k.v[3]=64+k.v[5];
 if(mode==3)k.v[3]=64+k.v[6];
 if(mode==4)k.v[2]=64+k.v[7];
 if(mode==5)k.v[3]=64+r;
 if(mode==6)k.v[2]=64+k.v[8];
 if(mode==7)k.v[2]=64+k.v[9];
 if(mode==8)k.v[4]=r;
}
}
