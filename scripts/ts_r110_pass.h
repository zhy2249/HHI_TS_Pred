// Isolated counterfactual arithmetic on existing R109. Pass 2 only.
#pragma once
#include <array>
#include <cstdlib>
#include <fstream>
#include <cstdint>
#include <cstdio>

namespace TsR110
{
struct Table
{
  unsigned row[10][512]{};
  Table()
  {
    const char *name=std::getenv("HHI_R110_ROWS");
    CHECK(!name || !*name,"R110 missing rows");
    std::ifstream file(name);
    for (auto &p : row) for (auto &q : p)
      CHECK(!(file>>q) || q>=512,"R110 invalid probability");
    std::string tail;
    CHECK(file>>tail,"R110 table length");
  }
};

struct Entry
{
  int l=-1,t=-1;
  unsigned predicted=0,first=0,after=0,value=0,budget=0,seen=0,flags=0;
  unsigned j=0,q=0;
  bool ready=false;
};

struct Block
{
  std::array<Entry,16> sites{};
  unsigned slot=0,visited=0;

  static unsigned cap(int x) {return unsigned(std::min(9,std::abs(x)));}
  unsigned previous(int i) const
  {
    CHECK(i<0 || i>15 || !sites[i].ready,"R110 noncausal lookup");
    return sites[i].value;
  }

  void begin(const CoeffCodingContext &c,const TCoeff *coeff,int scan,int lastFirst)
  {
    if (c.bdpcm()!=BdpcmMode::NONE) return;
    const unsigned lw=c.log2CGWidth(),lh=c.log2CGHeight();
    CHECK(lw+lh>4 || scan>lastFirst || c.remRegBins<4,"R110 invalid pass");
    const unsigned x=c.posX(scan),y=c.posY(scan),pos=c.blockPos(scan);
    const unsigned sx=x&((1u<<lw)-1),sy=y&((1u<<lh)-1);
    slot=(sy<<lw)+sx;
    Entry &e=sites[slot];
    CHECK(e.ready || scan-c.minSubPos()!=int(visited),"R110 repeated site");
    e.l=sx?int(slot)-1:-1;
    e.t=sy?int(slot)-int(1u<<lw):-1;
    const unsigned a=sx?previous(e.l):(x?cap(int(coeff[pos-1])):0);
    const unsigned b=sy?previous(e.t):(y?cap(int(coeff[pos-c.width()])):0);
    e.predicted=std::max(a,b);
    e.first=unsigned(std::abs(int(coeff[pos])));
    e.budget=unsigned(c.remRegBins);
  }

  template<class Read>
  unsigned observe(const CoeffCodingContext &c,const Ctx &ctx,unsigned id,unsigned cutoff,Read read)
  {
    if (c.bdpcm()!=BdpcmMode::NONE) return read();
    auto &e=sites[slot];
    CHECK(cutoff!=2+2*e.seen || cutoff>8,"R110 discontinuous threshold");
    if (cutoff==2)
    {
      static const Table table;
      const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
      e.j=TsTemporal::arithmeticRow(id,m.state_est());
      e.q=table.row[e.predicted][e.j];
      TsWire::trace.offer(28,id,64*e.j+32,64*e.q+32);
    }
    const unsigned b=read();
    e.flags|=b<<e.seen;
    ++e.seen;
    return b;
  }

  void end(const CoeffCodingContext &c,int value)
  {
    if (c.bdpcm()!=BdpcmMode::NONE) return;
    auto &e=sites[slot];
    CHECK(value<0 || value>11 || e.budget-e.seen!=unsigned(c.remRegBins),"R110 budget");
    e.after=unsigned(value);
    const unsigned r=e.after,p=e.predicted;
    e.value=std::min(9u,!r ? 0u : (r==1 && p ? p : r-unsigned(r<=p)));
    e.ready=true;
    ++visited;
  }

  void validate(CoeffCodingContext &c,const TCoeff *coeff)
  {
    for (unsigned i=0;i<visited;++i)
    {
      const int scan=c.minSubPos()+int(i);
      const unsigned lw=c.log2CGWidth(),lh=c.log2CGHeight();
      const unsigned idx=((c.posY(scan)&((1u<<lh)-1))<<lw)+(c.posX(scan)&((1u<<lw)-1));
      const auto &e=sites[idx];
      int a,b;
      c.neighTS(a,b,scan,coeff);
      const unsigned x=unsigned(std::abs(int(coeff[c.blockPos(scan)])));
      CHECK(!e.ready || e.value!=std::min(9u,x) || e.predicted!=std::max(cap(a),cap(b)),"R110 wrong true level");
      std::fprintf(stderr,"R110 %u %u %d %d %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
          i,idx,e.l,e.t,unsigned(std::abs(a)),unsigned(std::abs(b)),x,e.predicted,e.first,
          e.seen,e.flags,e.after,e.value,e.budget,lw,e.j,e.q);
    }
  }
};
}
