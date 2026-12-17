#pragma once
#include <algorithm>
#include "AtgPathShare.h"
#if JVET_BJUT_ATG_E83
#include "Atg83Evidence.h"
#include "Atg83Calibration.h"
#include "Atg9Calibration.h"
#include "Atg9Score.h"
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
  // CP3, one cell per syntax family, local to this arithmetic substream.
  // An estimate of zero uses the entire proposed correction. Scale 16 restores
  // the original row. The underlying S model is updated independent of this fit.
  struct Response
  {
    int64_t score = 0;
    uint32_t energy = 0;
    uint16_t proposal = 0;
    uint8_t scale = 0;
    uint8_t visits = 0;

    unsigned predict(unsigned base, unsigned v)
    {
      proposal = uint16_t(v);
      return ((16u - scale) * v + scale * base + 8u) >> 4;
    }
    void update(unsigned base, unsigned y)
    {
      const int d = int(proposal) - int(base);
      score += d * (2 * int(proposal) + 1 - 1024 * int(y));
      energy += uint32_t(d * d);
      if (!(++visits & 63u)) refresh();
    }
    void refresh()
    {
      const int64_t w = int64_t(energy) + (1 << 20);
      scale = score <= 0 ? 0 : uint8_t(std::min<int64_t>(16, (8 * score + w / 2) / w));
      if (energy >= (1u << 26))
      {
        energy /= 2;
        score /= 2;
      }
    }
  };
  static_assert(sizeof(Response)==16, "Unexpected CP3 state size");
  Response response[20]{};
  uint16_t texture9[144]{};
  // 1-based coordinates of the signalled last position, then clipped mass and occupancy.
  uint16_t spectra[4]{};
  AtgJoint14::Calibrator joint14[2]{};
  int pending14=0;
  AtgScore16::State score16{};
  // Reset with the substream. Tier 1 is the fallback before the first split visit.
  struct LocalBudget {
    // S17 counts only regular bins. A retired family cannot be read again in this substream.
    unsigned events17=0, last17=0;
    bool retired17=false;
    uint32_t address=~0u;
    unsigned visits=0, fine=0, previous=0, issued=0, tier=1;
    void enter(unsigned mode,unsigned x,unsigned y,unsigned area) {
      const uint32_t cell=(x>>7)+((y>>7)<<16);
      if(address!=cell) {
        last17=address==~0u?0:events17;
        events17=0;
        previous=fine;
        address=cell;
        visits=fine=issued=0;
      }
      const bool broad=area>=256, coarse=visits<16 || broad;
      const bool regular=visits<64 && fine<24;
      switch(mode){
        case 25: tier=regular ? 3:1; break;
        case 26: tier=(coarse && issued<32) ? 3:1; break;
        case 27: tier=(regular && (previous<48 || coarse)) ? 3:5; break;
        case 47: case 48: {
          retired17=retired17||events17>=2048;
          bool busy=(last17>=2048||events17>=2048);
          bool full=regular && (mode==47 || !busy || previous<32);
          tier=full?3:(broad?7:8);
          break;
        }
        case 49:
        case 45: case 46: tier=regular ? 3:(broad ? 7:8); break;
        case 44:
        case 39: case 40: tier=(regular && previous<32) ? 3:(broad ? 7:9);break;
        case 41:
        case 33: case 34: tier=3;break;
        case 42: case 43:
        case 37: case 38:
        case 35: tier=(regular && previous<32) ? 3:(broad ? 7:8);break;
        case 36:
        case 29: tier=(regular && previous<48) ? 3:7; break;
        case 30: tier=(regular && previous<48) ? 3:4; break;
        case 31: tier=(regular && previous<32) ? 3:(broad ? 7:8); break;
        case 32: tier=(regular && previous<48) ? 3:2; break;
        default: tier=visits<64 ? 3:1; break;
      }
      ++visits;
      fine+=!broad;
      issued+=tier==3;
    }
  } budget9;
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
