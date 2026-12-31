#pragma once
#include "wave.hpp"
namespace pulse {
struct Gate{
 int16_t sum=0;
 uint16_t mass=0;
};
struct Config{
 const char*name;
 int n,type=0,axis=0,scale=17,ridge=32,cap=14;
};
inline int addr(const Config&c,const Tone&t){
 int n=c.n;int i=t.col(n),j=t.row(n);
 if(c.axis==1)return n*i+j+(t.c>1)*n*n;
 if(c.axis==2)return n*i+j+(t.c-1)*n*n;
 if(c.axis==3)return n*(t.x*n/t.w)+t.y*n/t.h;
 if(c.axis==4)return n*(i/2)*2+j/2+2*n*n*(int(t.c>1));
 return n*i+j;
}
inline int weight(Gate x,const Config&c){
 if(c.type==2||c.type==3)return clamp(fix3::roundi(x.sum,c.scale),-16,16);
 int d=x.mass+c.ridge*256;
 int s=int(x.sum)*c.scale;
 if(c.type==1){
  int j=31-__builtin_clz(unsigned(d));
  return clamp(fix3::roundi(s*3,j+2),-16,16);
 }
 int k=31-__builtin_clz(unsigned(d)),ix=(d>>(k-3))-8;
 return clamp(fix3::roundi(int64_t(s)*inverse[ix],k+16),-16,16);
}
inline void evolve(Gate&a,int sum,int mass,const Config&c){
 int s=a.sum,b=a.mass;
 if(c.type==2||c.type==3){
  s+=sum-fix3::roundi(s,c.ridge);a.sum=int16_t(clamp(s,-32767,32767));return;
 }
 s+=sum;b+=mass;
 if(b>=(1<<c.cap)||abs(s)>=31744){
  s=fix3::roundi(s,1);b=(b+1)/2;
 }
 a.sum=int16_t(s);a.mass=uint16_t(b);
}
inline void add(int y,int q,int delta,int&g,int&h,const Config&c){
 int p=2*q+1,d=fix3::roundi(1024*y-p,2);
 int v=(p*(1024-p)+2048)>>12;
 int step=(c.type==2||c.type==4)?0:fix3::roundi(v*delta*11,8);
 g+=d+step;h+=v;
}
}

