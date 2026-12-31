#pragma once
#include "block.hpp"
// Contrast quantizer: use only signed powers of two for the log odds gap.
static inline int powstep(int x){
 int u=abs(x);int m=u>=12?16:u>=6?8:u>=3?4:u;
 return x<0?-m:m;
}
struct Small {
 int32_t g=0,d=0,h=0,j=0;
 void decay(int q){g-=divide(g,q);d-=divide(d,q);h-=divide(h,q);j-=divide(j,q);}
};
constexpr int mags[]={0,1,2,4,8,16};
constexpr int scale8=16*64;
static int recips[32],fromTick[129];
void startMath(){
 setup3();
 for(int j=0;j<32;j++)recips[j]=(2*(1<<22)+65+2*j)/(130+4*j);
 for(int k=0;k<=128;k++)fromTick[k]=int(lround((k-64)*log(2.)/2.));
}
inline int reciprocal(int numerator,int den,int top){
 assert(den>32);
 if(top==6)return int(rnd(int64_t(numerator)*scale8*2/den,1));
 int e=31-__builtin_clz(uint32_t(den)),t=(den>>(e-top))-(1<<top);
 if(top==0)return int(rnd(int64_t(numerator)*scale8*(((den>>(e-1))&1)?1:2),e+1));
 int slot=top==5?t:(t<<(5-top))+(1<<(4-top));
 return int(rnd(int64_t(numerator)*scale8*recips[slot],e+16));
}
struct Config {const char*name;int clock=3,weight=0,recip=5,update=0,coarse=0,lag=1,share=0,ridge=24;};
const Config configs[]={
 {"full",3,0,6,0,0,1},{"q5"},{"q3",3,0,3},{"q0",3,0,0},{"q3p",3,0,3,0,1},{"one0",3,0,5,1},{"one1",3,0,5,2},
 {"one2",3,0,5,3},{"one2p",3,0,5,3,1},{"one3",3,0,5,4,1},
 {"simple",3,0,3,3,2},{"fast",3,0,3,3,2,0},{"old8",3,0,3,0,2,0},{"slow",5,0,3,3,2},
 {"soft",3,1,3,3,2},{"hard",3,2,3,3,2},{"merged",3,0,3,3,2,1,1},
 {"fold",3,0,3,3,2,1,2},{"bias",3,0,3,3,2,1,0,12},{"safe",3,0,3,3,2,1,0,48}
};
struct Tag{
 int x,delta,slot,row;
};
inline int pool38(int role,int k){
 if(!k)return role;
 if(k==1)return unit6(role);
 if(role<=3)return role?1:0;
 if(role<=6)return 2;
 if(role<=9)return 3;
 if(role<=12)return 4;
 if(role<=16)return role==13?5:6;
 if(role<=19)return 7;
 if(role<=23)return 8;
 if(role<=27)return 9;
 return role-18;
}
inline int code_f(int ref,int tick){
 if(ref==512)return tick?int(tick>0?e10::oddsRow(256,tick+48):511-e10::oddsRow(256,48-tick)):512;
 return e10::oddsRow(ref,tick+48);
}
struct Local {
 Small stat; Gain used,queue;int count=0;
 Tag make(const Config&f,int base,int mid,int tick){
  int x=clamp(axis8[mid]-axis8[base]+fromTick[tick+64],-16,16);
  if(f.coarse)x=powstep(x);
  int k=clamp(readcode(used,x),-16,16);
  return Tag{x,k,0,code_f(mid,clamp(k+tick,-48,48))};
 }
 void add(const Config&f,int qpre,int y,const Tag&q){
  int prob=qpre;
  if(f.update)prob=q.row;
  int z=round4(y*1024-pmass(prob)),h=h8[prob],x=q.x;
  if(f.coarse==2)h=64>>info_clock(pmass(prob));
  int corr=0,axis=0;
  if(f.update==1)corr=axis=divide(h*q.delta*11,8);
  if(f.update==2) {corr=divide(h*used.offset*11,14);axis=divide(h*used.scale*x*11,14);}
  if(f.update==3) {corr=divide(h*used.offset*3,12);axis=divide(h*used.scale*x*3,12);}
  if(f.update==4)corr=axis=0;
  stat.h+=h;stat.g+=z+corr;stat.d+=(z+axis)*x;stat.j+=h*x*x;
  if(++count==(1<<f.clock)){
   int a=reciprocal(stat.g,stat.h+256*f.ridge,f.recip),b=reciprocal(stat.d,stat.j+64*256*f.ridge,f.recip);
   int lim=f.weight==1?12:f.weight==2?20:16;
   Gain m{int16_t(clamp(divide(a*lim,4),-1024,1024)),int16_t(clamp(divide(b*lim,4),-256,256))};
   if(f.lag){used=queue;queue=m;}else used=m;
   stat.decay(12-f.clock);count=0;
  }
 }
};
