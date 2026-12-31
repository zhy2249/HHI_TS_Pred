#pragma once
#include "site5.hpp"
#include <cstdint>
#include <algorithm>
namespace node5 {
using std::min;using std::max;
inline int logv(unsigned x){return x?32-__builtin_clz(x):0;}
inline int clip(int v,int h=31){return std::clamp(v,0,h);}
inline int once2(int a,int b){return 4*clip(a,7)+clip(b,3);}
constexpr int Q=48,U5=48;
inline void encode(uint8_t*k,const Position&z){
 const auto&t=z.t;auto&p=z.adj;
 int w=logv(z.w)-1,h=logv(z.h)-1,sz=w+h,fl=int(z.inter);
 int left=logv(p[24])+logv(p[25]),above=logv(p[26])+logv(p[27]);
 int delta=64+sz-int(t[74]);
 int n=0;
 auto use=[&](int x){k[n++]=uint8_t(clip(x));};
 int span=logv(t[1]),grad=logv(t[8]),variation=logv(t[6]);
 use(once2(w,(h-w)+1));use(8*fl+8*z.channel+z.depth);use((int(z.qp)-68)/2+16*fl);
 use((p[6]&3)*4+(p[7]&3)+16*z.channel);
 use(once2(z.layer,fl));use(once2(z.part,(w-h)+1));
 use(once2((z.x>>4)&7,(z.y>>4)&3));use(16*fl+sz);
 use(once2(logv(p[8]),logv(p[9])));use(once2(clip(p[10],7),p[11]/3));
 use(once2(p[12]-1,(int(p[13])+1)/3));use(once2((int(p[14])+int(p[15]))/3,int(p[12]+p[13])/5));
 use(once2(p[0],p[1]));use(once2(p[2],p[3]));use(once2(3+w-p[24],1+h-p[27]));
 use(once2(left,above/2));use(once2(p[20]/2,p[21]/2));
 use(once2(logv(p[16]),logv(p[17])));use(once2(p[22],p[23]));use(once2(logv(p[18]),logv(p[19])));
 use(int(p[12])+p[13]);use(once2(p[30],p[31]));use(once2(logv(p[28]),logv(p[29])));
 use(once2(p[10]+p[11]-2,int(p[20]+p[21])/5));
 use(grad);use(t[11]/2);use(once2(3+grad-span,grad/4));use(once2(3+grad-variation,variation/4));
 use((int(t[33])+3*sz-72)/4);use((int(t[35])+3*sz-72)/4);
 use(once2(t[12],t[27]));use(int(t[28])-48);
 use(t[74]?delta-48:0);use(t[89]);use(once2(t[90],t[93]));use(once2(t[83],t[84]));
 use(once2(t[94],t[95]));use(t[98]);use(t[78]);use(once2(t[97],t[96]));
 use(once2(t[62],t[63]));use(t[68]);use(once2(t[72],t[67]));use(once2(t[65],t[66]));
 use(t[27]?int(t[137])-16:0);use(once2(logv(t[124]),t[132]/2));
 use(t[27]?(int(t[141])-70)/4:0);use(once2(t[109]/3,t[27]));
}
}
