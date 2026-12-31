#pragma once
#include <cstdint>
#include <algorithm>
#include <cstdlib>
namespace e10 {
struct Point{
 uint16_t c,r,fast,slow,first,second,span,xEnd,yEnd,mask,position,mass,occupied,groupIndex;
 uint8_t phase,inter,channel,plane,kind,state,x,y,step,nz,group,edge,signs,qtdepth,prediction;
 uint8_t mode,skip,merge,affine,axis,hx,hy,maxX,maxY,reverse,rate,weight,zero,one,truth;
};
struct Region{
 uint16_t size[18],geo[20],spectrum[16],t[144];
};
struct Node {uint32_t index;Region data;};
static_assert(sizeof(Point)==58 && sizeof(Region)==396 && sizeof(Node)==400);
template<class State>
inline void sample(Region&out,const State&p){
 const auto &a=p.a;const auto &e=p.evidence;
 const uint16_t shape[18]={a.qp,a.channel,a.lw,a.lh,a.depth,a.qt,a.bt,a.split,a.part,a.legal,a.lw0,a.lh0,a.aw0,a.ah0,a.left,a.above,e.xclass,e.yclass};
 const uint16_t geo[20]={e.lm,e.am,e.pieces[0],e.pieces[1],e.half[0],e.half[1],e.offset[0],e.offset[1],e.cover[0],e.cover[1],e.thin[0],e.thin[1],e.flags[0],e.flags[1],e.narrow[0],e.narrow[1],e.dep,e.type,e.left,e.above};
 const uint16_t fs[16]={e.bandL,e.bandA,e.fillL,e.fillA,e.peaks[0],e.peaks[1],e.mean[0],e.mean[1],e.strong[0],e.strong[1],e.highest[0],e.highest[1],e.support[0],e.support[1],e.left,e.above};
 std::copy_n(shape,18,out.size);std::copy_n(geo,20,out.geo);std::copy_n(fs,16,out.spectrum);
 if(a.node)std::copy_n(p.texture9,144,out.t);else std::fill_n(out.t,144,uint16_t(0));
}
template<class State,class Prob> inline Point point(const State&p,unsigned ctx,const Prob&m){
 const auto&a=p.a;const auto&e=p.evidence;auto v=m.getStateUsed(),u=m.getState();
 Point z{};
 z.c=uint16_t(ctx);z.r=m.state_est();z.fast=v.first;z.slow=v.second;z.first=u.first;z.second=u.second;
 z.span=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
 z.xEnd=p.spectra[0];z.yEnd=p.spectra[1];z.mask=a.mask;z.position=a.ptr;z.mass=p.spectra[2];z.occupied=p.spectra[3];z.groupIndex=a.sub;
 z.phase=uint8_t(a.phase);z.inter=uint8_t(a.inter);z.channel=uint8_t(a.channel);z.plane=uint8_t(a.plane);
 z.kind=uint8_t(a.kind);z.state=uint8_t(a.state);z.x=uint8_t(a.x);z.y=uint8_t(a.y);z.step=uint8_t(std::min(255u,unsigned(a.step)));
 z.nz=uint8_t(std::min(255u,unsigned(a.nz)));z.group=uint8_t(a.group);z.edge=uint8_t(a.edge);z.signs=uint8_t(a.ns);z.qtdepth=uint8_t(a.td);z.prediction=uint8_t(e.prediction);
 z.mode=uint8_t(a.mode);z.skip=uint8_t(a.skip);z.merge=uint8_t(a.merge);z.affine=uint8_t(a.affine);
 z.axis=uint8_t(e.axis);z.hx=uint8_t(e.hx);z.hy=uint8_t(e.hy);z.maxX=uint8_t(e.mx);z.maxY=uint8_t(e.my);z.reverse=uint8_t(e.rev);
 z.rate=m.getWinSizes();z.weight=m.getAdaptRateWeight();z.zero=m.getAdaptRateOffset(false);z.one=m.getAdaptRateOffset(true);
 return z;
}
}
