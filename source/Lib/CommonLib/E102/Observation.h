#pragma once
#include <cstdint>
#include <algorithm>
#include <cstdlib>
namespace e102 {
struct Point{
 uint16_t c,r,fast,slow,first,second,span,xEnd,yEnd,mask,position,mass,occupied,groupIndex;
 uint8_t phase,inter,channel,plane,kind,state,x,y,step,nz,group,edge,signs,qtdepth,prediction;
 uint8_t mode,skip,merge,affine,axis,hx,hy,maxX,maxY,reverse,rate,weight,zero,one,truth;
};
template<class State,class Prob> inline Point point(const State&p,unsigned ctx,const Prob&m,unsigned raw){
 const auto&a=p.a;const auto&e=p.evidence;auto v=m.getStateUsed(),u=m.getState();
 Point z{};
 z.c=uint16_t(ctx);z.r=uint16_t(raw);z.fast=v.first;z.slow=v.second;z.first=u.first;z.second=u.second;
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

