#pragma once
#include <algorithm>
#include <cstdint>
namespace delta30 {
constexpr int components=10,alphabet=64,words=14*64;
struct Key {
 uint8_t v[components];
 static constexpr int start(int j){return (j+std::min(j,4))*64;}
 static constexpr int width(int j){return j<4?128:64;}
 unsigned id(int j)const{return start(j)+v[j];}
 static inline int code(int x,int y){return std::min(7,std::max(0,x))*8+std::min(7,std::max(0,y));}
 void common(int raw,int w,int h,int depth,int stage,int mode,int plane,int interqp,int skip,int merge,int dir,int area){
  v[4]=code(w,h);
  v[5]=std::min(63,stage*4+std::min(3,mode));
  v[6]=interqp;
  v[7]=raw>>3;
  v[8]=code(depth,plane);
  v[9]=code((skip&1)+2*(merge&1)+4*(interqp>>5),std::min(7,2*dir+std::min(1,area)));
 }
 void coefficient(int x,int y,int step,int state,int nz,int kind,int mass,int occ){
  v[0]=64+std::clamp(4*(step-1)+state,0,63);
  v[1]=64+code(occ,mass-occ);
  v[2]=64+2*std::clamp(x+y,0,31)+(kind>0);
  v[3]=64+4*std::clamp(nz,0,15)+std::min(3,kind);
 }
 void coding(int space,int occupied,int freq,int legal){
  v[0]=space;v[1]=occupied;v[2]=freq;v[3]=legal;
 }
};
}
