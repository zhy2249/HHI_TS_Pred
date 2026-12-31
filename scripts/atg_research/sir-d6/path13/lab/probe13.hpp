#pragma once
#include "observer13.hpp"
#include "pulse11.hpp"
#include "view9.hpp"
namespace update13{
using namespace future9;using namespace observation13;
inline string dest(int i){return "path13/work/"+to_string(i);}
inline string source(int i,const string&kind="snap"){
 ostringstream s;s<<"path13/work/"<<kind<<'/'<<setfill('0')<<setw(3)<<i<<"/base.data";return s.str();
}
constexpr int K=64;
inline float cut(float x){return clamp(x,-2.5f,2.5f);}
struct State{
 float first=0,last=0,lastM=0,lastR=0;int n=0,lastY=0;
 float bank[3][8]{};
 float observe[3][5]{};
 void read(float*out,const Prior&c,const Event&e,int r0,int mid,int q,int pre,int edge,int history){
  float a=prob4(e.u),f=c.u0/32768.f,s=c.u1/32768.f,t=c.v0/32768.f,b=c.v1/32768.f;
  float m=prob4(e.r),v=prob4(mid),r=prob4(r0),p=prob4(q);
  float w=a*(1-a),j=1.f/(w+.02f),step=prior[e.r]-prior[e.u],move=prior[q]-prior[e.r];
  float z[16]={1.f,prior[e.u]*.5f,step,move,(p-m)*j,(r-v)*j,pre/12.f,history/6.f,(f-s)*j,(t-f)*j,(b-s)*j,(s-a)*j,
    n?(a-first)*j:0,n?(a-last)*j:0,n?lastR:0,n?float(lastY)-last:0};
  for(int k=0;k<16;k++)out[k]=cut(z[k]);
  float inv=1.f/(p*(1-p)+.03f);
  for(int k=0;k<8;k++)out[16+k]=cut((k<4?z[8+k]:z[8+(k&3)])*cut(k<4?step:move));
  out[24]=cut(z[8]*z[1]);out[25]=cut(z[9]*z[1]);out[26]=cut(z[10]*z[1]);out[27]=cut(z[11]*z[1]);
  out[28]=cut(z[8]*abs(z[8]));out[29]=cut(z[9]*abs(z[9]));out[30]=cut(z[10]*abs(z[10]));out[31]=cut(z[12]*abs(z[12]));
  for(int k=0;k<3;k++){
   auto u=bank[k];float den=1/(u[6]+4.f);
   for(int l=0;l<5;l++)out[32+8*k+l]=cut(u[l]*den);
   out[32+8*k+5]=cut((u[7]*a-u[5])*den);
   out[32+8*k+6]=cut((u[7]*f-u[5])*den);
   out[32+8*k+7]=cut((u[7]*s-u[5])*den);
  }
  out[56]=cut(z[8]*(n<8));out[57]=cut(z[9]*(n<8));out[58]=cut(z[10]*(n<8));out[59]=cut(z[1]*(n<8));
  out[60]=cut((f-s)*inv);out[61]=cut((t-s)*inv);out[62]=cut((t-f)*inv);out[63]=cut((b-s)*inv);
 }
 void add(const Prior&c,const Event&e,int r0,int mid,int q,int y){
  float a=prob4(e.u),m=prob4(e.r),v=prob4(mid),r=prob4(r0),p=prob4(q);
  if(!n)first=a;
  last=a;lastY=y;lastM=m;lastR=y-p;n++;
  float d[8]={y-p,m-a,v-m,r-v,p-r,a,p*(1-p),1.f};
  for(int k=0;k<3;k++){
   int shift=k==0?int(c.rate>>4):k==1?int(c.rate&15):11;
   float u=1.f-ldexpf(1.f,-shift);
   for(int l=0;l<8;l++)bank[k][l]=bank[k][l]*u+d[l];
  }
 }
};
struct Stats{
 double g[K]{},H[K][K]{},n=0;
 inline void add(float*f,int q,int y){
  double a=prob4(q),g0=y-a,h=a*(1-a);n++;
  for(int i=0;i<K;i++){
   g[i]+=g0*f[i];double b=h*f[i];
   #pragma omp simd
   for(int j=0;j<=i;j++)H[i][j]+=b*f[j];
  }
 }
};
}
