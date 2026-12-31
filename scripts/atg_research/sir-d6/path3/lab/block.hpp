#pragma once
#include "meter.hpp"
static constexpr int num=38;
inline int round4(int q){return (q+(q>=0?2:-2))/4;}
struct Gain{int16_t offset=0,scale=0;};
struct Target{
 int32_t g=0,d=0,h=0,k=0,j=0;
 int64_t det(int ridge)const{int64_t a=ridge+h;return a*(j+64*ridge)-int64_t(k)*k;}
 template<int Power>void fade(){
  auto step=[](int32_t&x){x-=divround(x,Power,false);};
  step(g);step(d);step(h);step(k);step(j);
 }
 void leak(int power){
  g-=divide(g,power);d-=divide(d,power);h-=divide(h,power);k-=divide(k,power);j-=divide(j,power);
 }
 void add(int err,int fisher,int x){
  g+=err;d+=err*x;h+=fisher;k+=fisher*x;j+=fisher*x*x;
 }
 Gain solve(int ridge,int speed,int mode=0)const{
  int64_t a=ridge+h,b=k,c=j+64*ridge;
  int64_t delta=a*c-b*b;assert(a>0&&delta>0);
  auto quant=[&](int64_t n,int64_t den){
   if(!n)return int16_t(0);
   const int64_t u=abs(n)*int64_t(speed)*64;
   int val=int(min(int64_t(3072),(u+den/2)/den));
   return int16_t(n<0?-val:val);
  };
  if(mode==1)return {quant(g,a),0};
  if(mode==2)return {0,quant(d,c)};
  if(mode==3)return {quant(g,a),quant(d,c)};
  return {quant(g*c-d*b,delta),quant(d*a-g*b,delta)};
 }
};
struct Spec3 {const char*tag;int step,ridge,speed,joint,delay,bucket,clock;};
constexpr Spec3 versions[]={
 {"fp1",0,24,17,0,0,0,12},{"fp8",3,24,17,0,0,0,12},{"fp32",5,24,17,0,0,0,12},{"fp128",7,24,17,0,0,0,12},
 {"lag8",3,24,17,0,1,0,12},{"lag32",5,24,17,0,1,0,12},{"lag128",7,24,17,0,1,0,12},
 {"bat8",3,24,17,0,0,1,12},{"bat32",5,24,17,0,0,1,12},{"bat128",7,24,17,0,0,1,12},
 {"pipe8",3,24,17,0,1,1,12},{"pipe32",5,24,17,0,1,1,12},{"pipe128",7,24,17,0,1,1,12},
 {"local",5,8,12,0,1,1,12},{"long",5,24,17,0,1,1,14},{"quick",5,24,17,0,1,1,10},
 {"intercept",5,24,17,1,1,1,12},{"slope",5,24,17,2,1,1,12},{"separate",5,24,17,3,1,1,12}};
inline int32_t axis8[513],h8[513];
inline void setup3(){
 setup();
 for(int i=0;i<513;i++){
  double p=prob(i);axis8[i]=lround(log(p/(1-p))*8);h8[i]=max(1L,lround(256*p*(1-p)));
 }
}
inline int projectX(int base,int code){return clamp(axis8[code]-axis8[base],-16,16);}
inline int readcode(Gain w,int x){return divide(w.offset+w.scale*x,6);}
struct Channel{
 Target stats;
 Gain old,stage;
 int start=0;
 bool step(const Spec3&p,int diff,int h,int x){
  if(!p.bucket)stats.leak(p.clock);
  stats.add(diff,h,x);
  if(++start<(1<<p.step))return false;
  start=0;
  auto next=stats.solve(p.ridge*256,p.speed,p.joint);
  if(p.delay){old=stage;stage=next;}else old=next;
  if(p.bucket)stats.leak(p.clock-p.step);
  return true;
 }
};
