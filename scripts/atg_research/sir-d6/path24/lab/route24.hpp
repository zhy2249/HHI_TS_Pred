#pragma once
namespace route24{
using namespace std;
inline int raw_step(int s){return (s+194)/4-48;}
inline int symmetric(int x,int b){return (x+(1<<(b-1))-(x<0))>>b;}
inline int linear(int u,int d){
 int x=2*u+1;
 return clamp(u+int((int64_t(d*355)*x*(1024-x)+(1<<23)-(d<0))>>24),0,511);
}
inline int quadratic(int u,int d){
 int x=2*u+1;
 int response=(d*355*(int64_t(1)<<23)+int64_t(d*355)*(d*355)*(512-x)+(1<<13))>>14;
 return clamp(u+int((int64_t(response)*x*(1024-x)+(1LL<<32)-(d<0))>>33),0,511);
}
inline int step24(int u,int s,int mode){
 int d=raw_step(s);
 switch(mode){
  case 0:return u;
  case 1:return linear(u,d);
  case 2:return quadratic(u,d);
  case 3:return clamp(int(e10::parallel(u,d*4)),0,511);
  case 4:return linear(u,clamp(d,-8,8));
  case 5:return abs(d)>8?int(e10::oddsRow(u,d+48)):linear(u,d);
  case 6:return abs(d)>12?int(e10::oddsRow(u,d+48)):quadratic(u,d);
  case 7:return abs(d)>6?int(e10::oddsRow(u,d+48)):quadratic(u,d);
  default:return 0;
 }
}
}
