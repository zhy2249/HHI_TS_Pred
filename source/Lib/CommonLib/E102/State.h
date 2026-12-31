#pragma once
#include "Mode.h"
#include "CommonLib/Contexts.h"
#include "moment.h"
#include "Observation.h"
#include "Family.h"
namespace e102 {
struct Evidence
{
  uint16_t left, above, prediction, xclass, yclass, dep, type;
  uint16_t pieces[2], half[2], offset[2], cover[2], thin[2], flags[2], support[2], narrow[2];
  uint16_t axis, hx, hy, mx, my, rev;
  uint16_t bandL, bandA, fillL, fillA, peaks[2], mean[2], strong[2], highest[2];
};
struct View
{
  uint16_t phase,inter,qp,channel,lw,lh,depth,qt,bt,split,part,legal;
  uint16_t lw0,lh0,aw0,ah0,sm,mode,skip,merge,affine,td,mask,ypos,bpos,rpos;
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
// Each controller commits once at phase 15. Its publication excludes that outcome.
static_assert((-1 >> 1)==-1,"E10.2 needs an arithmetic signed shift");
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
  bool qpReady=false;
  View a{};
  Evidence evidence{};
  uint16_t spectra[4]{};
  Memory memory{};
  void start() {const unsigned id=mode;*this=State{};mode=id;}
  void enterTU(unsigned depth) {
    a.clearCoeff(); a.td=uint16_t(depth);
    a.phase=6; a.mask=a.ypos=a.bpos=a.rpos=a.plane=0;
  }
  unsigned limited(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  unsigned run(unsigned ctx,unsigned raw,const BinProbModel_Std& prob) {
    if (a.qp>0 && a.qp<=94) {
      if (families[ctx]==12) { slot=-1;return raw; }
      return limited(ctx,raw,prob);
    }
    return request(ctx,raw,prob);
  }
  unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  Moment adjust[6]{};
  int8_t slot=-1, feature=0;
  template<int I> inline unsigned project(int r,int d){
    slot=I;
    if constexpr(I>=0){
      feature=int8_t(std::clamp(d,-24,24));
      d=adjust[I].restore(d);
    }
    return parallel(r,d);
  }
  void advance(unsigned c,unsigned r,unsigned row,unsigned y) {
    if(slot>=0)adjust[slot].observe(feature,row,y);
    trail.see(c,r,y,memory.tick);
    memory.history=(memory.history<<16)|(2+2*c+y);
    memory.last=uint16_t(r);
    ++memory.tick;
  }
};
static_assert(sizeof(State)<=512,"State budget");
}
