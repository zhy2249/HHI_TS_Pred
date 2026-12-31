#pragma once
#include <cstdint>
#include <algorithm>
namespace e103{
inline int dir(int mode,int r,int d){
    if(mode==1)return (r>=256?16:-16);
    if(mode==2)return std::clamp(d*2,-24,24);
    if(mode==3)return std::clamp(d*4,-24,24);
    if(mode==4)return std::clamp(16*(d>0)-16*(d<0),-24,24);
    if(mode==5)return std::clamp(d+((r-256)>>4),-24,24);
    return std::clamp(d,-24,24);
}
struct Joint{
    int16_t b=0,w=0;int32_t sum=0,dot=0;uint8_t n=0;
    int shift(int mode,int z)const{
       int mult=(mode==6?16:mode==7?64:32);
       int wt=(mode==8?2:mode==9?4:1);
       return (mult*b+w*z*wt+512)>>10;
    }
    void add(int mode,int z,int row,int y){
       int phase=(mode==14?7:mode==15?3:15);
       int leak=(mode==10?7:mode==11?9:8);
       if(n==phase){
         int norm=mode==14?2:mode==15?4:1;
         int c=(1<<(leak-1));
         b+=((sum*norm-b+c)>>leak);
         w+=((dot*norm-w+c)>>leak);
         sum=dot=n=0;
       }else{
         int e=1024*y-2*row-1;
         sum+=e;dot+=(z*e)>>4;n++;
       }
    }
};
}
