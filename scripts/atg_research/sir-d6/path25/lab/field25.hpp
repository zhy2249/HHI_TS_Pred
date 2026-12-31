#pragma once
#include "events25.hpp"
namespace span25{
constexpr int Controls=32;constexpr int N=NF*32+Controls;
struct alignas(64) Entry{
 int16_t latent[16];int16_t hidden[16];
 void capture(const Full&u){
  memcpy(hidden,u.state.h,32);memcpy(latent,&u.same,32);
 }
};
struct Ctl{
 alignas(64)float x[Controls];
 void describe(const Entry&z,const Event&e,const Path&p,const Side&s,const Full&u){
  auto a=s.val;
  x[0]=1;x[1]=prior[e.u]/2;x[2]=(int(e.u)-256)/128.f;x[3]=u.amount/32.f;x[4]=u.secondary/32.f;
  x[5]=x[2]*x[3];x[6]=abs(x[3]);x[7]=x[2]*x[2]-.5f;
  x[8]=prior[p.u0]/2;x[9]=(p.u0-256)/128.f;x[10]=p.start;
  x[11]=s.layer/3.f;x[12]=(int(e.extra.quality&31)-12)/8.f;
  x[13]=e.extra.quality>>5;x[14]=x[8]*x[2];x[15]=x[8]*x[3];
  for(int j=0;j<16;j++)x[j+16]=z.hidden[j]/512.f;
 }
};
struct Sample{
 B x[64];float f[Controls];float w,l,err,diff;
};
inline unsigned ticket(unsigned n,unsigned clip){
 uint32_t a=n*2654435769u+63281u*(clip+1);a=(a^(a>>16))*65537u;a=(a^(a>>13))*2166136261u;return a^(a>>16);
}
}
