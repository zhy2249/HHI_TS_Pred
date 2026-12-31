#pragma once
#include <cstdint>
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <stdexcept>
#include "observer13.hpp"
namespace filter13{
using observation13::Prior;
using std::min;using std::max;using std::clamp;
inline int rd(int64_t z,int n){return int((z+(1LL<<(n-1)))>>n);}
inline int div13(int64_t n,int d){return int((n+(n>=0?d/2:-d/2))/d);}
inline int pp(int q){return 2*q+1;}
struct Item13{
 int u,m,v,b,p,k,h,scale,role;
 Prior ctx;
};
struct Price13{
 int16_t w[48]{};
};
struct Record13{
 int32_t gain=0,mass=0,age=0;
 int read(const int16_t*w,int u,int f,int s)const{
  int value=rd(int64_t(w[5])*u+int64_t(w[6])*f+int64_t(w[7])*s,11);
  int64_t z=int64_t(gain)+rd(int64_t(age)*value,8);
  return div13(z*1024,mass+16384);
 }
 void put(int l,int value,int prob){
  int cost=rd(prob*(1024-prob),8);
  gain+=value-rd(gain,l);
  mass+=cost-rd(mass,l);
  age+=256-rd(age,l);
 }
};
struct Ch13{
 uint16_t init=0,last=0;
 int16_t err=0,ref=0;
 uint16_t n=0;int16_t target=0;
};
template<int B,int Size>struct Storage{
 Ch13 head[Size]{};
 Record13 data[B?B:1][Size]{};
};
struct Features{
 int32_t x[24]{};
 int dx[5],u,f,s,cur;
 void read(const Item13&a,const Ch13&m,int nfeat){
  int U=pp(a.u),M=pp(a.m),V=pp(a.v),B=pp(a.b),Q=pp(a.p);
  int F=a.ctx.u0,S=a.ctx.u1,T=a.ctx.v0,A=a.ctx.v1;
  cur=Q;u=(U-m.init)*32;f=F-m.init*32;s=S-m.init*32;
  dx[0]=0;dx[1]=M-U;dx[2]=V-M;dx[3]=B-V;dx[4]=Q-B;
  int gain=(1<<28)/(U*(1024-U)+22020);
  auto step=[&](int delta){return clamp(rd(delta*gain,14),-1280,1280);};
  x[12]=step(u);if(nfeat==0)return;
  x[8]=step(F-S);x[9]=step(T-F);x[10]=step(A-S);x[11]=step(S-U*32);
  if(nfeat==1)return;
  x[0]=512;x[1]=clamp(a.scale*32,-1280,1280);
  for(int k=1;k<5;k++)x[k+1]=step(32*dx[k]);
  x[6]=clamp(div13(512*a.k,12),-1280,1280);x[7]=clamp(div13(512*a.h,6),-1280,1280);
  if(nfeat==2)return;
  x[13]=step((U-m.last)*32);x[14]=rd(m.err,1);x[15]=rd(m.ref,1);
  if(nfeat==3)return;
  x[16]=m.n<32?x[12]:0;
  auto corr=[&](int val){return clamp(rd(val*int64_t(gain)*(U-512),23),-1280,1280);};
  x[17]=corr(F-S);x[18]=corr(T-F);x[19]=corr(A-S);
  int d=step((Q-U)*32);
  x[20]=clamp(rd(d*abs(d),9),-1280,1280);
  x[21]=clamp(rd(x[12]*abs(x[12]),9),-1280,1280);
  x[22]=m.n<8?clamp(a.scale*64,-1280,1280):0;
  x[23]=m.n<8?512:0;
 }
 inline int drive(const int16_t*w,int y)const{
  int64_t g=int64_t(w[0])*(1024*y-cur);
  for(int i=1;i<5;i++)g+=int64_t(dx[i])*w[i];
  int d=int(w[5])+w[6]+w[7];
  return rd(g*32-int64_t(d)*u,11);
 }
};
template<int Mode> struct Filter13{
 static constexpr int lanes=Mode<8?0:Mode<16?1:Mode<20?2:3;
 static constexpr int degree=Mode<4||Mode==8||Mode==9?0:Mode==4||Mode==5||Mode==10||Mode==11?1:Mode<14||Mode>=16&&Mode<22?2:Mode<24?3:4;
 Storage<lanes,1362> buf;
 Price13 bank[37]{};
 Features z;
 int ctx,task,fast,slow,pre,delta;
 void reset(){std::memset(&buf,0,sizeof buf);}
 static int lane(int i){return lanes==1?2:lanes==2?(i?2:(Mode<18?0:1)):i;}
 int query(const Item13&v,int c){
  ctx=c;task=v.role;auto&m=buf.head[c];pre=v.m;
  if(!m.n||m.target!=task){m={};m.target=task;m.init=m.last=pp(v.u);for(int j=0;j<lanes;j++)buf.data[j][c]={};}
  fast=v.ctx.rate>>4;slow=v.ctx.rate&15;z.read(v,m,degree);
  auto*w=bank[task].w;int sum=0;
  for(int i=0;i<(degree==4?24:degree==3?16:13);i++)sum+=w[i]*z.x[i];
  int d=rd(sum,7);
  for(int i=0;i<lanes;i++)d+=buf.data[i][c].read(w+24+8*lane(i),z.u,z.f,z.s);
  delta=clamp(d,-12288,12288);
  return clamp(v.p+rd(int64_t(z.cur)*(1024-z.cur)*delta,25),0,511);
 }
 void commit(int y){
  auto&m=buf.head[ctx];m.n=min(65535,int(m.n)+1);m.last=uint16_t(m.init+z.u/32);m.err=1024*y-z.cur;m.ref=1024*y-pp(pre);
  for(int i=0;i<lanes;i++){
   int k=lane(i);int v=z.drive(bank[task].w+24+8*k,y);
   buf.data[i][ctx].put(k==0?fast:k==1?slow:11,v,z.cur);
  }
 }
};
}
