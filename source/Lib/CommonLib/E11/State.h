#pragma once
#include "Mode.h"
#include "source11.h"
#include "CommonLib/Contexts.h"
#include "chord.h"
#include "cell.h"
#include "Observation.h"
#include "Family.h"
#include "E11Spectrum.h"
#include "Ages.h"
namespace e11 {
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

struct State
{
  Trail trail{};
  std::array<uint8_t,80> geometry{};
  posterior11::Source ledger{};
  refinement::Spectrum energy{};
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
  unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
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
    trail.see(c,r,y,memory.tick);
    ledger.commit(c,families[c],y,r,memory.tick);
    memory.observe(c,r,y);
  }
};
static_assert(sizeof(State)<=1024,"State budget");
}
