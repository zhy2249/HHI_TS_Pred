#pragma once
#include <algorithm>
#include "AtgPathShare.h"
#if JVET_BJUT_ATG_E83
#include "Atg83Evidence.h"
#include "Atg83Calibration.h"
#endif
#include <cstdint>

// Local to a real arithmetic coder. No access to the unencoded suffix or to reconstructed pixels.
namespace AtgPath
{
inline unsigned bucket(unsigned v)
{
#if defined(__GNUC__) || defined(__clang__)
  return v ? 32 - __builtin_clz(v) : 0;
#else
  unsigned n = 0;
  while (v) { ++n; v >>= 1; }
  return n;
#endif
}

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
  Share mix;
#if JVET_BJUT_ATG_E83
  Atg83::Evidence evidence{};
  Atg83::Calibration control{};
#endif
  unsigned mode = 0;
  uint16_t node = 0, tu = 0;
  View a {};
  uint64_t history = 0;
  // prevPhase is reserved by the original implementation. The E8.2 decoder
  // uses it to hold the previous family plus one (zero at substream start).
  unsigned lastRow=0,prevNode=0,prevTU=0,prevPhase=0;
  unsigned epN=0,epWord=0,tick=0,ordinal=0,sinceGroup=0,external=0,preceding=0;
  unsigned last[1362]{},last0[20]{},last1[20]{};
  unsigned run=0,sinceSig=0,sinceGt=0;
  unsigned prevPlane=0,occupied=0,excess=0,visited=0,miss=0,activity=0,previous=0;
  unsigned prevShape=0,prevMask=0;
  void start()
  {
    history = 0;
    if (mode >= 2)
    {
      const unsigned id = mode;
      *this = State{};
      mode = id;
    }
  }
  void enterTU(unsigned depth)
  {
    a.clearCoeff();
    a.tu = ++tu;
    a.td = uint16_t(depth);
    a.phase = 6;
    a.mask=a.ypos=a.bpos=a.rpos=a.plane=0;
  }
  void ep(unsigned bits, unsigned n)
  {
    if (!n) return;
    epN += n;
    epWord = (n >= 3 ? bits : ((epWord << n) | (bits & ((1u << n) - 1)))) & 7;
  }
  unsigned token(unsigned i) const { return uint16_t(history >> (i*16)); }
  unsigned row(unsigned ctx, unsigned base, unsigned width);
  void push(unsigned ctx, unsigned base, unsigned bin);
};
} // namespace AtgPath
