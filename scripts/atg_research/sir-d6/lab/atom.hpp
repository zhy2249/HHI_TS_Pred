#pragma once
#include "coeff.hpp"
#include "ep_sites.hpp"
#define CM_TRAINER 1
#include "../../sir-d5/meta/E10Probability.h"
constexpr int F=12, Keys=64, Events=1424, Reads=Events+48+32+16;
static float prior[513];static double price[513][2];static int table0[513][97];
inline void setup(){
 for(int i=0;i<=512;i++){
  double p=i==512?.5:(i+.5)/512.;
  prior[i]=log(p/(1.-p));price[i][0]=-log2(1.-p);price[i][1]=-log2(p);
  for(int j=0;j<97;j++)table0[i][j]=(i==512?(j==48?512:j<48?511-int(e10::oddsRow(256,96-j)):int(e10::oddsRow(256,j))):int(e10::oddsRow(i,j)));
 }
}
constexpr int Groups=3;
struct Atom{
 uint16_t id,r;U y,group,band,grade,kind,key[F];
 inline bool pass()const{return id==65535;}
 int out(int i)const{return i==0?id:i==1?Events+group:i==2?Events+48+band:Events+80+grade;}
 int in(int i)const{return (i<6?i:6+(i-6)+(F-6)*kind)*Keys+key[i];}
 void set(const Event&e,const Side&z){
  r=e.role==37?512:e.r;y=e.y;
  if(e.role==37&&(z.line==4160||z.line==4648)){id=65535;return;}
  int a=e.role==37?1363+ep_site(z.line):e.c;
  int g=e.role==37?min(47,37+epkind(z.line)):int(e.role);
  assert(a<Events&&g<48);id=a;group=g;
  int delta=e.r-e.u;
  band=e.role==37?16:e.r/16;grade=min(7,len(abs(delta)))+(delta<0?8:0);
  auto&f=e.extra;const auto*t=z.val;
  key[0]=f.quality;key[1]=pack(e.lw/2,e.lh/2);key[2]=pack(e.depth,e.plane);
  key[3]=4*(e.phase%16)+min(3,int(e.mode));key[4]=min(63,int(z.layer)*8+(e.skip&1)*4+2*(e.merge&1)+(e.extra.quality>>5));
  key[5]=f.recency;
  if(e.role==37){
   kind=2;
   key[6]=pack(t[3],t[4]);key[7]=pack(t[0],t[1]);key[8]=e.earlier;key[9]=e.prefix&63;key[10]=pack(t[2],t[0]-t[1]);key[11]=pack(e.already,e.run);
  }else if(which(e)>=0){
   kind=1;
   int x=t[2],yv=t[3],u=t[4],v=t[5],w=t[0],h=t[1],s=t[6];
   key[6]=pack(3+x-u,3+yv-v);key[7]=pack(s/2,t[8]);key[8]=pack(logbin(x+yv),logbin(u+v));
   key[9]=pack(t[15],logbin(max(0,int(t[14])-t[15])));key[10]=pack(quant(x,w),quant(yv,h));key[11]=pack(t[7],t[12]);
  }else{
   kind=0;key[6]=f.sp;key[7]=f.occupied;key[8]=f.fr;key[9]=f.route;key[10]=f.legal;key[11]=f.shape;
  }
  for(auto i:key)assert(i<64);
 }
};
constexpr int Inputs=Keys*(6+Groups*(F-6));
constexpr int D6N=Inputs+Reads+Events*4;
constexpr int baseRead=Inputs, baseWrite=baseRead+Reads, baseGate=baseWrite+2*Events;
static_assert(baseGate+2*Events==D6N);
inline int interval(int q,float x){
 return table0[q][clamp(int(lroundf(x*(16.f/logf(2.f))))+48,0,96)];
}
