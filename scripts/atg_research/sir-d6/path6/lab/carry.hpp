#pragma once
#include "events.hpp"
namespace d6{
struct Memo{int g=0,h=0;};
struct Rule{
 const char*name;int read,loss,link,pace,strength,ridge;
 int raw=0,delay=0;
};
constexpr Rule tests[]={
 {"residual",0,1,0,10,2,2}, {"oppose",0,0,1,10,6,2},{"host",0,0,1,10,6,2,1},{"deep",0,0,1,10,6,2,2},
 {"combined",0,1,2,10,3,2},{"fast",0,1,2,6,3,2},{"slower",0,1,2,12,3,2},
 {"penalty",0,1,2,10,3,12},{"joint",1,1,2,10,4,2},{"joint3",1,1,2,10,3,2},
 {"jointR",1,1,2,10,4,12},{"reverse",1,1,-1,10,3,2},
 {"jointEP",1,1,2,10,4,2,3},{"bypass",1,1,0,10,4,2,4},
 {"small",2,1,2,10,9,0},{"middle",2,1,2,10,10,0},{"long",2,1,2,10,11,0},{"wide",2,1,2,10,12,0},
 {"shorter",2,1,2,8,10,0},{"strong",2,1,3,10,11,0},{"one",2,1,1,10,10,0},{"only",2,0,1,10,10,0},
 {"simple",2,1,2,12,11,0},{"slowDiff",2,0,2,12,10,0},
 {"lapse",2,1,2,10,11,0,0,1},{"predict",2,1,2,10,11,0,0,2},
 {"late0",3,1,2,10,11,0},{"late1",3,1,2,10,12,0}};
constexpr int nt=sizeof(tests)/sizeof(Rule);
inline int shrink(int q,int b){return fix3::roundi(q,b);}
inline int scalar(const Rule&a,Memo&v,const Record&t){
 if(t.kind==3||(t.task==37&&a.raw!=3&&a.raw!=4)||(a.raw==4&&t.task!=37))return t.q;
 int k=0;
 if(a.read<2){
  int d=v.h+256*a.ridge;
  k=std::clamp(int(round(double(v.g)*a.strength/d)),-16,16);
 }else k=std::clamp(shrink(v.g,a.strength),-16,16);
 int r=table0[t.q][48+k];
 int q=pm(a.read?r:t.q),u=pm(t.u);
 int cond=a.raw==1?pm(t.m)-u:a.raw==2?q-pm(t.m):q-u;
 int push=shrink(a.loss*(1024*int(t.y)-q)-a.link*cond,2);
 int st=v.g+push-shrink(v.g,a.pace);
 if(a.read<2){
  v.g=st;v.h+=((q*(1024-q)+2048)>>12)-shrink(v.h,a.pace);
 }else if(a.read==2)v.g=std::clamp(st,-32767,32767);
 else v.g=16*std::clamp(shrink(st,4),-2047,2047);
 return r;
}
}
