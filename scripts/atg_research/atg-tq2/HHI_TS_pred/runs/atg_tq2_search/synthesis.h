#pragma once
#include "basis_table.h"
#include "shape.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <stdexcept>
namespace lift {
using Plane=std::array<int32_t,1024>;
constexpr int Q=16384;
inline int divide(int64_t x,int64_t y){
  return x<0?-int((-x+y/2)/y):int((x+y/2)/y);
}
inline int cls(int i,int w){return (i&1)+2*((i/w)&1);}
inline void transform(Plane&buf,int w,int h,bool inverse){
  Plane t;
  auto W=dct(w);auto H=dct(h);
  for(int i=0;i<h;i++)for(int a=0;a<w;a++){
    int64_t v=0;
    for(int k=0;k<w;k++)v+=int64_t(buf[i*w+k])*W[inverse?k*w+a:a*w+k];
    t[i*w+a]=divide(v,Q);
  }
  for(int i=0;i<w;i++)for(int a=0;a<h;a++){
    int64_t v=0;
    for(int k=0;k<h;k++)v+=int64_t(t[k*w+i])*H[inverse?k*h+a:a*h+k];
    buf[a*w+i]=divide(v,Q);
  }
}
inline int clipped(int x,int t){return x-std::clamp(x,-t,t);}
inline int closure(int mask){
 switch(mask){case 7:case 11:case 13:case 14:return 15;default:return mask;}
}
// Codes: 1 base, 2 conservative, 3 incoming, 4 radius, 5 level, 6 phase, 7 two-stage phase.
struct Map{
 int w,h,t;
 Plane label{},input{},phase{},index{},rad{};
 void geometry(const int *pos){
   int n=w*h;std::array<dq::Costs,1024> prefix;
   dq::Costs a={0,dq::INF,dq::INF,dq::INF},b{};
   int s=0;
   for(int i=n-1;i>=0;--i){
     int j=pos[i],m=label[j];phase[j]=s;
     int k=index[j]=dq::rec(s,m);s=dq::tr(s,m);
     prefix[i]=a;a=dq::advance(a,k,false);
   }
   for(int i=0;i<n;i++){
      int p=pos[i];
      if(!label[p])rad[p]=dq::cell(0,prefix[i],b).lhs;
      b=dq::advance(b,index[p],true);
   }
 }
 void field(const Plane&src,Plane&out,int mode)const{
   const int n=w*h;
   int mask=0;Plane a;
   for(int j=0;j<n;j++){
     a[j]=j?128*src[j]:0;
     if(a[j])mask|=1<<cls(j,w);
   }
   out.fill(0);
   if(!mask)return;
   transform(a,w,h,true);
   Plane b{};
   for(int i=0;i<n;i++){
     auto edge=[&](int j){
       int u=clipped(a[i]-a[j],t);
       b[i]-=u;b[j]+=u;
     };
     if(i%w)edge(i-1);
     if(i>=w)edge(i-w);
   }
   for(int i=0;i<n;i++)b[i]=-b[i];
   transform(b,w,h,false);
   const int reach=closure(mask);
   auto X=eigen(w);auto Y=eigen(h);
   for(int i=1;i<n;++i){
     if(src[i]||!(reach>>cls(i,w)&1))continue;
     int z=mode==1?0:mode==4?rad[i]:mode==3?6*(2-(phase[i]&1)):12;
     int z2=mode==1?144:z*z;
     int64_t d=int64_t(X[i%w]+Y[i/w])*z2+int64_t(mode==1?8:24)*144*Q;
     out[i]=divide(int64_t(b[i])*z2*Q,128*d);
   }
 }
 void synth(int mode,Plane&z)const{
   const int n=w*h;
   z=input;if(!mode)return;
   Plane src=input,delta{};
   if(mode>=5)for(int i=1;i<n;i++)
     if((mode==5?std::abs(label[i]):std::abs(index[i]))<2)src[i]=0;
   field(src,delta,mode>=5?2:mode);
   for(int i=1;i<n;i++){
     if(mode==7&&!label[i])continue;
     z[i]=std::clamp(z[i]+delta[i],-32768,32767);
   }
   if(mode==7){
     field(z,delta,2);
     for(int i=1;i<n;i++)if(!label[i])z[i]=std::clamp(z[i]+delta[i],-32768,32767);
   }
 }
};
}
