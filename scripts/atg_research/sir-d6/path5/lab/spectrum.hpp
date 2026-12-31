#pragma once
#include "path.hpp"
namespace p5 {
struct Pack{
 int16_t coefficient;
 uint16_t border;
 uint16_t rms;
 U qp,flag;
 bool valid()const{return flag&1;}
 bool inter()const{return flag&2;}
 bool plain()const{return flag&4;}
 int level()const{return flag>>4;}
};
static_assert(sizeof(Pack)==8);
struct Band{
 int id,poc,x,y,w,h,comp,qp,mode,mean,tr,joint;
};
static_assert(sizeof(Band)==48);
struct Surface{
 Band b{};vector<int16_t>p;
 float norm=0;
 Pack project(const Entry&u)const{
  if(!b.id)return Pack{};
  int x=u.x,y=u.y,w=b.w,h=b.h;
  assert(w==u.w&&h==u.h&&u.comp==b.comp&&b.qp>=0&&b.qp<128);
  auto i=y*w+x;double m=0;int n=0;
  for(int j=max(y-1,0);j<=min(y+1,h-1);j++)for(int a=max(x-1,0);a<=min(x+1,w-1);a++)if((a||j)&&(a!=x||j!=y)){
   m+=abs(int(p[j*w+a]));n++;
  }
  return {p[i],uint16_t(lround(m/max(n,1))),uint16_t(min(65535l,lround(norm))),U(b.qp),U(1+2*(b.mode!=1)+4*(b.tr==0)+8*(b.joint!=0)+16*min(15,b.tr))};
 }
};
}

