#pragma once
#include "Mode.h"
#include "CommonLib/Contexts.h"
#include "chord.h"
#include "cell.h"
#include "Observation.h"
#include "Family.h"
namespace e104 {
struct Evidence
{
  uint8_t left, above, prediction, xclass, yclass, dep, type;
  uint8_t pieces[2],half[2],offset[2],cover[2],thin[2],flags[2],support[2],narrow[2];
  uint8_t axis, hx, hy, mx, my, rev;
  uint8_t bandL,bandA,fillL,fillA,peaks[2],mean[2],strong[2],highest[2];
};
struct View
{
  uint8_t phase,inter,qp,channel,lw,lh,depth,qt,bt,split,part,legal;
  uint16_t lw0,lh0,aw0,ah0;
  uint8_t sm,mode,skip,merge,affine,td,mask,plane,x,y,kind,state,group,edge;
  uint16_t ypos,bpos,rpos,sub,step,nz,ns,ptr;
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
// Each controller commits once at phase 7. Its publication excludes that outcome.
static_assert((-1 >> 1)==-1,"E10.4 needs an arithmetic signed shift");
// Zero code is invalid. Ages > 190 are interchangeable for every compiled test.
// Repair at most one lane per visit, never on the path producing this bin's row.
// Only the previous identifier and its clock are needed.
struct Trail {
  uint16_t ids[20]{};
  uint8_t stamp[20]{};
  uint8_t chain=0,prior=0;
  unsigned code(unsigned i)const{return ids[i];}
  unsigned age(unsigned i,unsigned t)const{return ids[i]?uint8_t(t-stamp[i]):0;}
  void see(unsigned c,unsigned,unsigned,uint32_t k){
    const unsigned g=families[c],j=k&31;
    if(j<20 && uint8_t(k-stamp[j])>=192)stamp[j]=uint8_t(k-192);
    stamp[g]=uint8_t(k);
    ids[g]=uint16_t(1+c);
    chain=prior==g+1?uint8_t(std::min(255,int(chain)+1)):1;
    prior=g+1;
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
  unsigned full(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob){
    const bool light=(this->a.qp)<=94;
    const unsigned blocked=light?0u:0u;
    if(!(this->a.qp) || ((blocked>>families[ctx])&1u)){slot=-1;return raw;}
    return full(ctx,raw,prob);
  }
  Cell adjust[6]{};
  int8_t slot=-1, feature=0;
  template<int I> inline unsigned project(int r,int d){
    slot=I;
    if constexpr(I>=0){
      feature=int8_t(std::clamp(d,-24,24));
      d=adjust[I].updateScore(d,4);
    }
    return emit<2>(r,d);
  }
  void advance(unsigned c,unsigned r,unsigned row,unsigned y) {
    if(slot>=0)adjust[slot].arrive(feature,row,y);
    trail.see(c,r,0,memory.tick);
    memory.history=(memory.history<<16)|(2+2*c);
    memory.last=uint16_t(r);
    ++memory.tick;
  }
};
static_assert(sizeof(State)<=256,"State budget");
}
