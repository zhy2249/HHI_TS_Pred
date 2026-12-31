#pragma once
#include "shape.h"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <map>
#include <tuple>
using namespace std;
using namespace dq;
struct Head{int p,x,y,w,h,q,t,intra,org,pred,last,nz,lo,hi,qp,skip;};
struct Item{int q,x,z,pos;};
struct Group{int n=0;double err=0,sse=0,gain=0,den=0,basegain=0,source=0,gain2=0;};
struct Scale{
 int tr,alt,shift,scale;double unit,pixel;
 Scale(const Head&u){
   int a[2][6]={{40,45,51,57,64,72},{57,64,72,80,90,102}};
   int e=__builtin_ctz(u.w)+__builtin_ctz(u.h);alt=e&1;tr=5-e/2;shift=7-(u.q+1)/6-tr+alt;
   scale=a[alt][(u.q+1)%6];unit=ldexp(double(scale),-shift);pixel=ldexp(1.,-2*tr+alt);
 }
 int operator()(int k)const{
   const auto level=[&](int j){return shift>0?(scale*j+(1<<(shift-1)))>>shift:scale*j*(1<<(-shift));};
   int a=abs(k),v=level(a);if(a&&a<64){int b=63/a;v=((1024-b)*v+b*level(a+1))>>10;}
   return (k<0?-1:1)*min(v,32767);
 }
};
