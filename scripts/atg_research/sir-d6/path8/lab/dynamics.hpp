#pragma once
#include "route8.hpp"
namespace path8 {
// Readout in score units. A direct slope of 1/256 tick per unit is the model scale.
struct Slow{
 int16_t v=0;
 int value()const{return fix3::roundi(v,5);}
 void put(int d,int){
  v=int16_t(clamp(int(v)+fix3::roundi(d,2)-fix3::roundi(v,9),-32767,32767));
 }
};
struct Short{
 Cell a{};
 int value()const{return a.s;}
 void put(int d,int){a.put(d);}
};
struct Adaptive{
 uint16_t value0=0;
 int value()const{
  int g=int(value0>>7)-((value0>>15)<<9);
  int count=value0&127;
  int shift=len(16+count)-3;
  return fix3::roundi(g,shift);
 }
 void put(int d,int h){
  int g=int(value0>>7)-((value0>>15)<<9),count=value0&127;
  if(count>=123||abs(g)>241){count>>=1;g=fix3::roundi(g,1);}
  g=clamp(g+fix3::roundi(d,6),-255,255);
  count=min(127,count+fix3::roundi(h,18));
  value0=uint16_t((unsigned(g)&511)*128+count);
 }
};
struct Wide{
 int32_t g=0;uint32_t v=0;
 int value()const{
  int e=len(256+v)-4;
  return fix3::roundi(g,e);
 }
 void put(int d,int h){
  g+=fix3::roundi(d,2)-fix3::roundi(g,10);
  v+=unsigned(fix3::roundi(h,14))-unsigned(fix3::roundi(v,10));
 }
};
struct Fees{
 Slow z;Short a;Adaptive b;Wide c;
 inline void update(int d,int h){
  z.put(d,h);a.put(d,h);b.put(d,h);c.put(d,h);
 }
};
constexpr int Choices=2*Key;
struct Kernel {
 double s[Choices+1][Choices]{};
 inline void add(const int*x,double d,double h) {
  for(int k=0;k<Choices;k++)if(x[k]){
   s[Choices][k]+=x[k]*d;double a=h*x[k];auto p=s[k];
   for(int j=0;j<=k;j++)p[j]+=a*x[j];
  }
 }
};
}
