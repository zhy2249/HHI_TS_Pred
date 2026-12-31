#pragma once
#include "rom.hpp"
namespace fix3 {
constexpr int sections[38]={1,1,1,1,3,3,3,6,6,6,4,4,4,5,5,5,5,2,2,2,7,7,7,7,8,8,8,8,7,9,9,9,8,9,9,8,7,0};
inline int scaleof(int r){return r==512?0:r<256?-magnitude[r]:magnitude[511-r];}
inline int scaleadd(int t){return t<0?-channel[-t]:channel[t];}
inline int roundi(int64_t z,int n){return int(z<0?-((-z+(1LL<<(n-1)))>>n):((z+(1LL<<(n-1)))>>n));}
inline int approx(int num,int den){
 int k=31-__builtin_clz(unsigned(den));
 int slot=(den>>(k-3))-8;
 return roundi(int64_t(num)*inverse[slot],k+6);
}
inline int quant(int a){
 int v=a<0?-a:a;
 int b=v>=12?16:v>=6?8:v>=3?4:v;
 return a<0?-b:b;
}
struct Coeff{int16_t dc,ac;};
struct Bin{
 int32_t sum,cross,h,hx;
 Coeff active,pending;
 uint8_t count;
};
struct Read{int x,step;};
static inline Read project(const Bin&bin,int u,int mid,int t){
 int x=quant(scaleof(mid)-scaleof(u)+scaleadd(t));
 int dk=std::clamp(roundi(bin.active.dc+bin.active.ac*x,6),-16,16);
 int kk=std::clamp(t+dk,-48,48);
 return {x,kk};
}
inline void observe(Bin&bin,Read prior,int q,int y){
 int p=q==512?512:2*q+1;
 int v=std::min(p,1024-p),x=prior.x;
 int h=64>>((v<130)+(v<55)+(v<23));
 int d=roundi(1024*y-p,2);
 int a=roundi(h*3*bin.active.dc,12),b=roundi(h*3*bin.active.ac*x,12);
 bin.sum+=d+a;bin.cross+=x*(d+b);
 bin.h+=h;bin.hx+=h*x*x;
 if(++bin.count==8){
  bin.count=0;bin.active=bin.pending;
  bin.pending.dc=int16_t(std::clamp(approx(bin.sum,bin.h+6144),-1024,1024));
  bin.pending.ac=int16_t(std::clamp(approx(bin.cross,bin.hx+393216),-256,256));
  bin.sum-=roundi(bin.sum,9);bin.cross-=roundi(bin.cross,9);
  bin.h-=roundi(bin.h,9);bin.hx-=roundi(bin.hx,9);
 }
}
template<int Size>struct Bank{
 static_assert(Size==10||Size==38);
 Bin b[Size]{};
 Bin& target(int role){return b[Size==10?sections[role]:role];}
 void reset(){std::fill_n(b,Size,Bin{});}
};
}
