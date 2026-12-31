#pragma once
#include "Mode.h"
#include "CommonLib/Contexts.h"
#include "Transfer.h"
#include "Observation.h"
#include "Family.h"
namespace e101 {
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
  uint16_t site,node,tu,phase,inter,qp,channel,lw,lh,depth,qt,bt,split,part,legal;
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

inline unsigned bits(unsigned x){return x?unsigned(32-__builtin_clz(x)):0u;}
inline uint16_t clip(int x){return uint16_t(std::clamp(x,0,65535));}
struct Memory{uint64_t history=0;uint16_t last=0;uint32_t tick=0;};
struct Accumulator{
  int32_t base=0, scale=0, error=0, dot=0;
  uint8_t count=0;
};
static_assert((-1>>1)==-1, "Arithmetic right shift required");
struct Trail{
  uint32_t stamp[20]{}; // event clock
  uint16_t saved[20]{},code[20]{};
  uint64_t stack=0;
  uint32_t pulse=0;
  uint16_t chain=0,prior=0;
  void see(int c,int q,int y,uint32_t k){
      unsigned g=families[c];
      stamp[g]=uint32_t(k)+1;saved[g]=uint16_t(1+2*q+y);code[g]=uint16_t(1+c);
      chain=prior==g+1?uint16_t(std::min(255,int(chain)+1)):1;
      prior=g+1;
      stack=(stack<<6)|((g+1)*2+y);
      pulse=(pulse<<2)|((unsigned(q>=256)!=unsigned(y))<<1)|unsigned(y);
  }
};
struct State
{
  Trail trail{};
  unsigned mode=0;
  uint16_t node=0,tu=0;
  View a{};
  Evidence evidence{};
  uint16_t spectra[4]{};
  Memory memory{};
  Region region{};
  unsigned prev=~0u;
  void start() {const unsigned id=mode;*this=State{};mode=id;}
  void enterTU(unsigned depth) {
    a.clearCoeff(); a.tu=++tu; a.td=uint16_t(depth);
    a.phase=6; a.mask=a.ypos=a.bpos=a.rpos=a.plane=0;
  }
  Accumulator active[20]{};
  int feature=0;
  unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  unsigned respond(unsigned group,unsigned raw,int score){
    const auto& h=active[group];
    feature=std::clamp(score,-24,24);
    // d and the published block estimates are in 1/64 units.
    int offset=(32*h.base+h.scale*feature+131072)>>18;
    return twoFine(raw,score+offset);
  }
  void advance(unsigned c,unsigned r,unsigned row,unsigned y) {
    auto &h=active[families[c]];
    int e=1024*int(y)-int(2*row+1);
    h.error+=e;
    h.dot+=(feature*e)>>4;
    if(++h.count==8){
       h.base+=h.error-(h.base>>9);
       h.scale+=h.dot-(h.scale>>9);
       h.error=h.dot=0;h.count=0;
    }
    trail.see(c,r,y,memory.tick);
    memory.last=uint16_t(r);
    memory.history=(memory.history<<16)|(2+2*c+y);
    ++memory.tick;
  }
};
static_assert(sizeof(State)<=1024);
} // namespace e101
