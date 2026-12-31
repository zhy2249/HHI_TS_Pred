#pragma once
#include "flows17.hpp"
namespace studio17{
constexpr int W=48,J=2*W;
template<class E>inline void features(const E&u,const Event&e,int16_t*z){
 _mm256_storeu_si256((__m256i*)z,u.low);
 _mm256_storeu_si256((__m256i*)(z+16),u.hidden);
 int s=e.role==37?0:u.amount, k=u.stage,raw=e.role==37?256:e.u;
 int q=u.record==512?256:u.record;
 int shift=s+4*k,diff=u.correction+fix3::scaleadd(k),m=2*q-511;
 auto cut=[](int x){return clamp(x,-96,96);};
 z[32]=32;z[33]=cut(m>>2);z[34]=cut(s);z[35]=cut(shift);
 z[36]=cut(u.filter.shift*4+u.adv*4);
 z[37]=cut(4*fix3::quant(diff));z[38]=cut(q-raw);z[39]=cut(8*(u.record-u.row));
 z[40]=cut(abs(shift)-20);z[41]=cut((abs(m)-256)>>2);
 z[42]=cut(k*4-u.filter.shift*4);z[43]=cut((shift*m)>>8);
 z[44]=cut((s*m)>>8);
 z[45]=cut((k*m)>>6);z[46]=cut((e.role==37?0:int(e.r)-raw));
 z[47]=cut((u.residue+64)>>7);
}
struct Stack17{
 int mode=0;
 int mass[W]{};
 int16_t h[2][W]{},sum[W]{};int age=0;
 int32_t count=0;
 inline void advance(const int16_t*f,int err){
  int v=std::abs(err);int w=(v*(1024-v)+512)>>10;
  for(int i=0;i<W;i++){
   int t=f[i]*f[i];
   if(mode==1)mass[i]+=w;
   if(mode==2)mass[i]+=(w*t+2048)>>12;
   if(mode==3)mass[i]+=(w*t+512)>>10;
   if(mode==4)mass[i]+=w;
   if(mode==5)mass[i]+=(t+8)>>4;
  }
  for(int i=0;i<W;i++)sum[i]+=((f[i]*err+128)>>8);
  count++;
  if(++age==4){
   age=0;
   for(int a=0;a<2;a++){
    int r=a?10:4;for(int i=0;i<W;i++){
     int z=h[a][i];
     int gain=mode==1?512+2*mass[i]:mode==2||mode==3?256+mass[i]:mode==4?64+mass[i]:mode==5?512+mass[i]:2048;
     int rho=a?(gain+32)>>6:gain;
     h[a][i]=std::clamp(z-((z*rho+16384)>>15)+sum[i],-32768,32767);
    }
   }
   std::fill_n(sum,W,0);std::fill_n(mass,W,0);
  }
 }
};
struct Sums17{
 double grad[J]{},h[J][J]{},n=0;
};
struct Block17{
 int sub=0;
 alignas(64)float grad[J]{},h[J][J]{};
 void flush(Sums17&r){
  r.n+=sub;sub=0;
  for(int i=0;i<J;i++){
   r.grad[i]+=grad[i];grad[i]=0;
   for(int j=0;j<=i;j++){r.h[i][j]+=h[i][j];h[i][j]=0;}
  }
 }
 void charge(const int16_t*f,const Stack17&s,int q,int y,Sums17&out){
  alignas(64)float v[J];
  for(int a=0;a<2;a++)for(int i=0;i<W;i++)v[a*W+i]=float(s.h[a][i]*f[i])*(1.f/65536);
  float p=prob4(q),e=y-p,w=p*(1-p);
  for(int i=0;i<J;i++){
   float r=v[i];grad[i]+=e*r;float b=w*r;
   #pragma omp simd
   for(int j=0;j<=i;j++)h[i][j]+=b*v[j];
  }
  if(++sub>=2048)flush(out);
 }
};
}
