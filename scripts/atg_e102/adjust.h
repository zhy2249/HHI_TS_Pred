#pragma once
#include "link102.h"
namespace e102 {
// 16 fresh observations, oldest score used for the entire block.
// 32-bit signed accumulators, 16-bit residual sums and signed 8-bit clipped code.
struct Adjust{
 int base=0,slope=0;
 int16_t error=0,weighted=0;
 uint8_t count=0;
 int query(int d,unsigned mode)const{
    if(!mode)return d;
    int term=mode==2?0:slope*std::clamp(d,-24,24);
    return d+floor2(32*base+term+131072,18);
 }
 void observe(int d,int r,int q,int y,unsigned mode){
    if(!mode)return;
    int e=y*1024-2*(mode==3?r:q)-1;
    error+=e;weighted+=floor2(std::clamp(d,-24,24)*e,4);
    if(++count==16){
       base+=error-floor2(base,8);
       slope+=weighted-floor2(slope,8);
       count=0;error=weighted=0;
    }
 }
};
struct Mixer{
 Adjust cell[20]{};
};
}
