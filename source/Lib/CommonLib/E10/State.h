#pragma once
#include "Mode.h"
#include "Evidence.h"
namespace e10 {
struct Evidence
{
  uint16_t left, above, lm, am, prediction, tool, xclass, yclass, dep, type;
  uint16_t r, rr, b, bb, diag, nst;
  uint16_t pieces[2], half[2], offset[2], cover[2], thin[2], flags[2], support[2], narrow[2];
  uint16_t axis, hx, hy, ax, ay, mx, my, rev, lastX, lastY;
  uint16_t bandL, bandA, fillL, fillA, peaks[2], mean[2], strong[2], highest[2];
  uint16_t dc, top[5], px[5], py[5], total, count, gt, tr;
};
struct View
{
  uint16_t site,node,tu,phase,inter,qp,channel,lw,lh,depth,qt,bt,split,part,legal,col;
  uint16_t lw0,lh0,aw0,ah0,left,above,sm,mode,skip,merge,affine,td,mask,ypos,bpos,rpos;
  uint16_t plane,sub,x,y,step,nz,kind,state,ns,group,ptr,edge;

  void clearCoeff() { sub=x=y=step=nz=kind=state=ns=group=ptr=edge=0; }
  void enterPlane(unsigned stage, unsigned component)
  {
    clearCoeff();
    phase = uint16_t(stage);
    plane = uint16_t(component + 1);
  }
};

struct State
{
  unsigned mode=0;
  uint16_t node=0,tu=0;
  View a{};
  Evidence evidence{};
  uint16_t spectra[4]{};
  uint16_t texture9[144]{};
  Memory memory{};
  Region region{};
  unsigned prev=~0u;
  void start() {const unsigned id=mode;*this=State{};mode=id;}
  void enterTU(unsigned depth) {
    a.clearCoeff(); a.tu=++tu; a.td=uint16_t(depth);
    a.phase=6; a.mask=a.ypos=a.bpos=a.rpos=a.plane=0;
  }
  unsigned predict(const Point&);
  template<class Prob> unsigned request(unsigned c,const Prob& m) {
    if(prev!=a.node){sample(region,*this);prev=a.node;}
    return predict(point(*this,c,m));
  }
  void advance(unsigned c,unsigned r,unsigned y) {
    if(mode==4){
      memory.last=uint16_t(r);memory.history=(memory.history<<16)|(2+2*c+y);++memory.tick;
    }else if(mode) memory.observe(c,r,y);
  }
};
} // namespace e10
