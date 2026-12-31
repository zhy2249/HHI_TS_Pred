#pragma once
#include "schedule25.hpp"
namespace span25{
constexpr int NF=64,Slots=32,Bits=8;
using B=uint8_t;
static inline int clip(int v,int n){return min(n,max(0,v));}
struct History{
 uint32_t stops=0,nonzero=0,large=0; int groups=0,age=0;
 void reset(){stops=nonzero=large=0;age=groups=0;}
 void post(int exponent){
  stops=(stops<<4)|unsigned(exponent);nonzero=(nonzero<<1)|(exponent>0);large=(large<<1)|(exponent>1);groups++;age=exponent?0:min(15,age+1);
 }
};
struct Path{
 B x[NF];B start;int u0;
 void make(const Event&e,const Side&s,const History&hist,int score){
  const auto*t=s.val;
  int w=t[0],h=t[1],a=t[2],b=t[3],u=t[4],v=t[5],step=t[6],st=t[7],n=t[8],g=t[9],budget=t[10],gap=t[11],r=t[12],m=t[14],o=t[15];
  assert(w&&h&&step>=1&&step<=16&&o<=5&&m<=45&&m>=o&&r<=1&&st<4);
  int z=m-o,rad=a+b,area=u+v,pc=e.c<445?0:e.c<711?1:2;
  int qual=e.extra.quality,inter=qual>>5,prev=hist.stops&15;
  start=r;u0=e.u;
  auto l=[](int x){return min(7,len(unsigned(x)));};
  auto xy=[](int a,int b){return 4*clip(a,7)+clip(b,3);};
  int dx=quant(a,w),dy=quant(b,h);
  x[0]=1;x[1]=16*r+(e.u>>5);x[2]=8*pc+2*st+r;x[3]=min(31,m);
  x[4]=o*4+min(3,l(z));x[5]=min(31,z);x[6]=clip(m-2*o+8,31);x[7]=clip(m-3*o+12,31);
  x[8]=xy(n,g);x[9]=n+16*r;x[10]=g+16*r;x[11]=4*min(7,(step-1)/2)+st;
  x[12]=xy(l(rad),min(3,l(area)/2));x[13]=min(31,rad);x[14]=xy(l(w)-1,max(0,l(h)-3));x[15]=xy(l(a),l(b)/2);
  x[16]=4*st+16*r+min(3,n);x[17]=l(gap)+8*st;x[18]=xy(l(budget),min(3,step/4));x[19]=l(budget)*4+2*r+inter;
  x[20]=xy(dx,dy/2);x[21]=xy(dy,dx/2);x[22]=xy(3+a-u,2+b-v);x[23]=xy(3+b-v,2+a-u);
  x[24]=clip(16+rad-area,31);x[25]=min(31,4*abs(l(rad)-l(area))+2*(rad>area)+(rad==0));x[26]=xy(l(rad),2*(a==0)+(b==0));x[27]=xy(l(rad),min(3,g));
  x[28]=16*inter+min(15,(qual&31)>>1);x[29]=min(7,int(s.layer))*4+min(3,int(e.plane));x[30]=8*min(3,int(e.mode))+st+4*r;x[31]=xy(l(w+h),l(area)/2);
  x[32]=8*min(3,prev)+l(hist.age);x[33]=16*r+(hist.nonzero&15);x[34]=16*r+(hist.large&15);
  x[35]=min(7,prev)+8*st;x[36]=xy(l(hist.groups),min(3,hist.age));x[37]=min(7,prev)+8*min(3,int((hist.stops>>4)&15));x[38]=xy(min(7,z),min(3,prev));x[39]=xy(prev,min(3,o));
  int nn=__builtin_popcount(hist.nonzero&255),ng=__builtin_popcount(hist.large&255);
  x[40]=xy(nn,min(3,ng));x[41]=xy(nn,min(3,n));x[42]=clip(16+2*ng-nn,31);x[43]=xy(l(hist.age),min(3,n));
  x[44]=xy(7+l(area)-l(rad),min(3,l(z)));x[45]=xy(l(gap),min(3,l(z)));x[46]=2*min(15,step-1)+r;x[47]=xy(n,step/4);
  x[48]=4*min(7,e.u>>6)+min(3,g);x[49]=4*min(7,e.u>>6)+min(3,l(z));x[50]=xy(e.u>>6,min(3,o));x[51]=xy(e.u>>6,st);
  x[52]=min(31,int(e.u)>>4);x[53]=xy(l(z),st);x[54]=xy(l(z),2*r+inter);x[55]=8*min(3,(qual&31)>>3)+l(rad);
  x[56]=xy((qual&31)>>2,l(z)/2);x[57]=xy(l(area),min(3,o));x[58]=min(31,int(t[11]));x[59]=xy(len(max(w,h)),st);
  x[60]=xy(l(gap),r*2+inter);x[61]=clip((score+128)>>3,31);x[62]=xy(l(area),min(3,int(e.plane)));x[63]=xy(l(rad),e.plane*2+inter);
  for(auto k:x)assert(k<Slots);
 }
};
using I=unsigned;
static inline int substage(const Event&e,const Side&s){return which(e)<0?-1:int(s.val[12]);}
struct Stream{
 int expected=-1,epoch=0;History hist;Path row{};
 void reset(){expected=-1;epoch=0;hist.reset();}
 bool capture(const Event&e,const Side&s,int sum,int frame){
  int k=substage(e,s);
  if(k<0){assert(expected==-1);return false;}
  if(epoch!=frame){assert(expected==-1);reset();epoch=frame;}
  if(expected==-1){row.make(e,s,hist,sum);expected=k;}
  assert(expected==k&&k<8);
  return true;
 }
 void post(int y){
  if(!y||expected==7){hist.post(expected+y);expected=-1;}
  else expected++;
 }
};
}
