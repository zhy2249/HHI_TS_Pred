#pragma once
#include <cstdint>
namespace node5 {
struct Position{
 uint32_t at;
 uint16_t x,y,w,h,depth,part,channel,inter,qp,layer;
 uint16_t t[144];
 uint16_t adj[32];
};
static_assert(sizeof(Position)==376);
template<class S,class P> inline void read(Position&z,unsigned offset,const S&s,const P&p){
 auto&v=s.a;auto&e=s.evidence;auto&u=p.currArea().block(p.chType);
 z.at=offset;z.x=u.x;z.y=u.y;z.w=u.width;z.h=u.height;
 z.depth=v.depth;z.part=v.part;z.channel=v.channel;z.inter=v.inter;z.qp=v.qp;z.layer=e.type;
 for(int i=0;i<144;i++)z.t[i]=s.texture9[i];
 uint16_t a[]={e.left,e.above,e.lm,e.am,e.prediction,e.tool,e.xclass,e.yclass,
  e.pieces[0],e.pieces[1],e.thin[0],e.thin[1],e.support[0],e.support[1],e.narrow[0],e.narrow[1],
  e.peaks[0],e.peaks[1],e.mean[0],e.mean[1],e.strong[0],e.strong[1],e.highest[0],e.highest[1],
  v.lw0,v.lh0,v.aw0,v.ah0,e.flags[0],e.flags[1],e.cover[0],e.cover[1]};
 for(int i=0;i<32;i++)z.adj[i]=a[i];
}
}
