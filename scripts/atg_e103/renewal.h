#pragma once
#include "trail.h"
namespace e101{
using ExtraValue=std::array<uint16_t,64>;
struct Renewal {
 uint8_t binCount[2][20]{};
 uint16_t mark[20]{};
 static unsigned shape(unsigned w,unsigned h,unsigned intensity,unsigned phase){
     return (w+h)+32*phase+512*intensity;
 }
 void see(const Point&a,const Region&n,unsigned t){
    const int g=families[a.c];
    if((t&31)==0)std::fill_n(binCount[(t>>5)&1],20,uint8_t(0));
    ++binCount[(t>>5)&1][g];
    unsigned intensity=unsigned(bits(1+a.span));
    mark[g]=uint16_t(shape(n.size[2],n.size[3],intensity,a.phase));
 }
 ExtraValue read(const Point&a,const Region&n,const Trail&h,unsigned t)const{
    ExtraValue out{};
    const unsigned rotating=(t>>5)&1; const unsigned j=t&31;
    const int g=families[a.c];
    auto count=[&](unsigned i){return int(32*(j?binCount[rotating][i]:0)+(32-j)*binCount[1^rotating][i]);};
    for(int i=0;i<20;i++)out[i]=count(i);
    out[20]=count(g);out[21]=clip(int(1024+count(13)-count(12)));
    out[22]=count(12)+count(13);
    out[23]=count(0)+count(1)+count(2)+count(3)+count(4);
    out[24]=count(6)+count(7);out[25]=count(9)+count(10);
    out[26]=count(16)+count(17);out[27]=clip(1024+2*count(0)-count(10));
    const int l=n.size[2],r=n.size[3],s=l+r;
    const int m=mark[g],prev=(m&31),stage=(m>>5)&15,span=m>>9;
    out[28]=prev;out[29]=clip(s+32-prev);out[30]=stage;
    out[31]=clip(32+int(a.phase)-stage);
    out[32]=span;out[33]=clip(32+s-span);
    out[34]=clip(32+int(bits(a.span))-span);
    out[35]=clip(32+s-int(mark[0]&31));
    out[36]=clip(32+s-int(mark[10]&31));
    out[37]=clip(32+s-int(mark[13]&31));
    out[38]=mark[0]&31;out[39]=mark[10]&31;
    out[40]=mark[13]>>9;out[41]=mark[10]>>9;
    out[42]=clip(s*8+n.size[0]);out[43]=clip(160+s*8-n.size[0]);
    out[44]=clip(512+a.first/64-a.second/64);
    out[45]=clip(512+2*int(a.first>>6)-int(a.second>>6));
    out[46]=clip(512+2*int(a.second>>6)-int(a.first>>6));
    out[47]=clip(32+s-int(bits(a.position)));
    out[48]=clip(64+2*a.mass-3*a.occupied);out[49]=clip(64+2*a.mass-5*a.occupied);
    out[50]=clip(64+2*a.mass-7*a.occupied);out[51]=clip(64+int(a.mass)-int(a.occupied)*a.occupied);
    out[52]=clip(512+(a.x+a.y)*2-a.xEnd-a.yEnd);out[53]=clip(512+(a.x+a.y)*4-a.xEnd-a.yEnd);
    out[54]=clip(512+int(a.mass)-2*a.occupied-int(bits(a.position)));
    out[55]=clip(512+int(a.mass)-2*a.occupied+int(bits(a.position)));
    out[56]=clip(32+s-2*std::max(n.spectrum[0],n.spectrum[1]));
    out[57]=clip(32+s-2*std::min(n.spectrum[0],n.spectrum[1]));
    out[58]=clip(64+2*s-n.spectrum[0]-n.spectrum[1]-a.hx-a.hy);
    out[59]=clip(64+int(a.hx)+a.hy-int(n.spectrum[10])-n.spectrum[11]);
    out[60]=clip(64+s-int(n.spectrum[10])-n.spectrum[11]);
    out[61]=clip(32+int(n.spectrum[0])-n.spectrum[1]);
    out[62]=clip(32+int(n.size[10])+n.size[11]-int(n.spectrum[0]));
    out[63]=clip(32+int(n.size[12])+n.size[13]-int(n.spectrum[1]));
    return out;
 }
};
}
