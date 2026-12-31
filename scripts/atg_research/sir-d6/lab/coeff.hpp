#pragma once
#include "extra.hpp"
constexpr int Fd=44,Outcomes=8;
const char*keynames[Fd]={"mass","occ","excess","contrast","nonzero","large","state","position","last","hwidth","xy","radius","direction","step","gap","mask","type","edge","lane","spent","vol","shape","rel","tail","band","slope","concentration","filled","occupied_gap","exposure","support","parity","axis","region","projection","comp","tree","gapxy","tier","previous","before","geometry","qp","phase"};
inline int val(int v){return clamp(v,0,63);}
inline int pack(int x,int y){return clamp(x,0,7)*8+clamp(y,0,7);}
inline int quant(int x,int den){return clamp((8*x+den/2)/max(1,den),0,7);}
inline int logbin(int q){return min(7,len(q));}
inline int which(const Event&e){return e.role==31?0:e.role>=13&&e.role<=16?1:-1;}
struct Features{int idx[Fd]{};int target=0;
 void make(const Event&e,const Side&z){
  auto*a=z.val;
  const int w=a[0],h=a[1],x=a[2],y=a[3],u=a[4],v=a[5],s=a[6],st=a[7],n=a[8],g=a[9],mass=a[14],occ=a[15];
  const int radius=x+y,limit=u+v,r=max(1,radius),depth=w+h,tail=max(1,limit),rise=mass-occ;
  target=min(7,int(a[12]));
  assert(w>0&&h>0&&s>=1&&s<=16&&n<16&&occ<=5&&mass<=45&&target<Outcomes);
  assert(!!target==(e.role!=31));
  int j=0;
  idx[j++]=mass;idx[j++]=occ;idx[j++]=val(rise);idx[j++]=val(mass-2*occ+8);
  idx[j++]=n;idx[j++]=g;idx[j++]=st;idx[j++]=val(radius);idx[j++]=val(limit);idx[j++]=pack(len(w)-1,len(h)-1);
  idx[j++]=pack(logbin(x),logbin(y));idx[j++]=pack(logbin(radius),logbin(limit));idx[j++]=pack(quant(x,r),quant(u,tail));
  idx[j++]=s;idx[j++]=val(a[11]);idx[j++]=a[16];idx[j++]=min(63,int(e.mode));idx[j++]=a[13];
  idx[j++]=pack(s/2,n);idx[j++]=logbin(a[10]);idx[j++]=pack(logbin(a[11]),logbin(a[10]));
  idx[j++]=pack(quant(x,w),quant(y,h));idx[j++]=pack(quant(radius,depth),quant(limit,depth));
  idx[j++]=val(32+radius-limit);idx[j++]=pack(quant(radius,tail),logbin(limit));
  idx[j++]=pack(quant(x,w),quant(u,w));idx[j++]=pack(occ,logbin(rise));
  idx[j++]=pack(n,g);idx[j++]=val(n-occ+8);
  idx[j++]=pack(quant(n,17-s),quant(g,n+1));idx[j++]=pack(logbin(w+h),min(7,limit));
  idx[j++]=pack(occ,mass&1);idx[j++]=pack(logbin(min(x,y)),logbin(max(x,y)));
  idx[j++]=pack(logbin(radius),quant(x,r));idx[j++]=pack(quant(radius,tail),quant(y,r));
  idx[j++]=min(63,int(e.plane));idx[j++]=pack(int(e.depth),int(a[17]));
  idx[j++]=pack(3+x-u,3+y-v);idx[j++]=val(z.layer);
  idx[j++]=e.word&63;idx[j++]=min(63,int(e.earlier));idx[j++]=pack(quant(2*min(x,y),r),quant(2*min(u,v),tail));
  idx[j++]=e.extra.quality;idx[j++]=pack(logbin(s),logbin(a[11]));
  assert(j==Fd);
 }
};
