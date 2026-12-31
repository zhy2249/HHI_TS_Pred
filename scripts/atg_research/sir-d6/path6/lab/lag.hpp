#pragma once
#include "events.hpp"
namespace d6{
constexpr int ND=6;
constexpr int bankcount=22;
struct Clock{int group,bits;};
constexpr Clock clocks[bankcount]={{0,0},{0,2},{0,4},{0,6},{0,8},{0,10},{0,12},{1,0},{1,2},{1,4},{1,6},{1,8},{1,10},{1,12},{2,4},{2,8},{2,12},{3,4},{3,8},{3,12},{4,8},{4,12}};
inline int index(const Record&t,int k){
 int q=scale64(t.q),u=scale64(t.u);
 switch(k){
  case 0:return t.c;
  case 1:return t.task;
  case 2:return unit(t.task);
  case 3:return 8*t.task+q/64;
  default:return 8*t.task+u/64;
 }
}
struct Trace{
 float error=0,host=0,innovation=0,basis=0,fisher=0,last=0,age=0;
 void add(int y,float p,float q,float m,float rate){
  error+=(y-q)-rate*error;
  host+=(m-p)-rate*host;
  innovation+=(q-m)-rate*innovation;
  fisher+=q*(1-q)-rate*fisher;
  basis+=p-rate*basis;
  last=p;
  age+=1-rate*age;
 }
 void build(float*x,float p,float q,float h,float rate)const{
  float v=1.f/(fisher+2.f);
  x[0]=error*v;
  x[1]=host*v;
  x[2]=innovation*v;
  x[3]=age>0?(p*age-basis)*v:0.f;
  x[4]=(q-p);
  x[5]=age>0?p-last:0.f;
 }
};
struct Gram{
 double g[ND]{},h[ND][ND]{};
 int n=0;
 void add(const float*x,float d,float w){
  n++;for(int i=0;i<ND;i++){
   float t=x[i];g[i]+=d*t;float v=w*t;
   for(int j=0;j<=i;j++)h[i][j]+=v*x[j];
  }
 }
};
}
