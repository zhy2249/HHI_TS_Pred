#pragma once
#include "observe12.hpp"
namespace study12 {
constexpr int R12=7,M12=8,L12=R12*M12;
struct State12 {
 float g[R12][M12]{};
 float first=0,previous=0;
 int count=0;
 void query(const Charged&v,float*out){
  float a=prob(v.u),m=prob(v.m),b=prob(v.b),r=prob(v.r),x=prob(v.v);
  float t[8]={v.y-r,m-a,x-m,b-x,r-b,a,r*(1.f-r),1.f};
  bool on=count>0;
  for(int j=0;j<R12;j++){
   auto&p=g[j];float*src=out+j*M12;
   float w=1.f/(p[6]+4.f);
   for(int i=0;i<5;i++)src[i]=p[i]*w;
   src[5]=(p[7]*a-p[5])*w;
   src[6]=on?clip12((a-previous)/(a*(1-a)+.02f),2.):0;
   src[7]=on?clip12((a-first)/(a*(1-a)+.02f),2.):0;
   float factor=1.f-1.f/(1<<(j*2));
   for(int i=0;i<M12;i++)p[i]=factor*p[i]+t[i];
  }
  if(!count)first=a;
  previous=a;count++;
 }
};
struct Gram12 {
 double d[L12]{},H[L12][L12]{},cnt=0;
};
struct Local12{
 int cnt=0;float d[L12]{},H[L12][L12]{};
 void flush(Gram12&v){
  if(!cnt)return;
  v.cnt+=cnt;
  for(int i=0;i<L12;i++){
   v.d[i]+=d[i];d[i]=0;
   for(int j=0;j<=i;j++){v.H[i][j]+=H[i][j];H[i][j]=0;}
  }
  cnt=0;
 }
 void add(const Charged&v,const float*f,Gram12&last){
  float p=prob(v.r),g=v.y-p,h=p*(1-p);
  for(int i=0;i<L12;i++){
   d[i]+=g*f[i];float r=h*f[i];
   #pragma omp simd
   for(int j=0;j<=i;j++)H[i][j]+=r*f[j];
  }
  if(++cnt==2048)flush(last);
 }
};
}
