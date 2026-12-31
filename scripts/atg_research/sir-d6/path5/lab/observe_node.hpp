#pragma once
#include "fields.hpp"
#include "site5.hpp"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
namespace origin6{
using B=uint8_t;
inline unsigned address=0,part=0,rice=0,ri=0,layer=0;
inline B fence=0;
inline B pos[20]{};
template<class C>inline C&tag(C&x,unsigned a){address=a;part=0;rice=0;ri=0;return x;}
inline node5::Position last{};
inline unsigned event=0;
inline bool dirty=true;
template<class S,class P>void tap(const S&s,const P&p){node5::read(last,event,s,p);dirty=true;}
inline void blank(){last={};last.at=event;dirty=true;}
inline void save(Mark &a){
 static FILE*fn=std::fopen("node.data","wb");
 static FILE*fv=std::fopen("exact.tmp","wb");
 if(dirty){if(!fn||std::fwrite(&last,sizeof(last),1,fn)!=1)std::abort();dirty=false;}
 uint16_t row[]={a.t,a.u,a.r};
 if(!fv||std::fwrite(row,sizeof(row),1,fv)!=1)std::abort();
 event++;fence=0;
}
inline void ep(unsigned word,unsigned n){
 if(n>32)std::abort();
 for(unsigned j=0;j<n;j++){
  Mark x{};x.t=uint16_t(1362+2048*((word>>(n-1-j))&1));x.u=x.r=256;
  x.v.val[0]=n;x.v.val[1]=j;x.v.val[2]=part;x.v.val[3]=rice;x.v.val[4]=ri;
  save(x);
 }
 if(part!=1)address=0;
}
template<class S,class P>inline void regular(unsigned c,unsigned y,unsigned u,unsigned r,const S&s,const P&m){
 Mark x{};x.t=uint16_t(c+2048*y);x.u=u;x.r=r;
 B*f=x.v.val;
 auto&a=s.a;auto&v=s.evidence;
 if(a.phase==8){
  std::memcpy(f,pos,20);
  f[12]=a.kind;f[13]=a.edge;f[14]=s.spectra[2];f[15]=s.spectra[3];f[16]=a.mask;f[17]=a.td;
  f[18]=a.group;f[19]=a.mode;
 }else{
  auto x0=m.getState(),x1=m.getStateUsed();
  f[0]=a.sub;f[1]=a.part;f[2]=a.td;f[3]=a.mask;f[4]=a.affine;f[5]=a.col;
  f[6]=v.axis;f[7]=v.hx;f[8]=v.hy;f[9]=v.mx;f[10]=v.my;f[11]=v.rev;
  f[12]=B(x0.first>>7);f[13]=B(x0.second>>7);f[14]=B(x1.first>>7);f[15]=B(x1.second>>7);
  f[16]=v.prediction;f[17]=m.getWinSizes();f[18]=s.refs.distance;f[19]=s.refs.qualityGap;
 }
 save(x);address=0;
}
template<class C>inline void sub(const C&c){
 fence|=16;std::memset(pos,0,sizeof pos);pos[0]=c.width();pos[1]=c.height();
 pos[4]=c.posX(c.scanPosLast());pos[5]=c.posY(c.scanPosLast());
}
template<class C>inline void step(const C&c,int i,int state,int nz,int gt1,int budget){
 pos[2]=c.posX(i);pos[3]=c.posY(i);pos[6]=i-c.minSubPos()+1;pos[7]=state;pos[8]=nz;pos[9]=gt1;
 pos[10]=std::min(255,std::max(0,budget));pos[11]=std::min(255,c.scanPosLast()-i);
}
}
