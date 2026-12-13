// R108 pricing probe. The native stream and the image returned by the
// ordinary R100 decoder never use the alternate arithmetic interval.
#pragma once
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cerrno>
#include <cstdint>

namespace TsR108
{
inline uint64_t mass(const char *name)
{
  const char *s=std::getenv(name);
  CHECK(!s || !*s || *s=='-', "missing R108 mass");
  char *end=nullptr;
  errno=0;
  const auto n=std::strtoull(s,&end,10);
  CHECK(errno || !end || *end || !n || n>=(UINT64_C(1)<<40),"R108 invalid mass");
  return n;
}

struct Slot
{
  int left=-1,top=-1;
  unsigned pos=0,prior=0,j=0,q=0,gt=0,par=0,next=0,rank=0;
  bool done=false;
};

struct Group
{
  std::array<Slot,16> slots{};
  unsigned processed=0;

  unsigned find(const CoeffCodingContext &c,int scan)
  {
    const unsigned lw=c.log2CGWidth(),lh=c.log2CGHeight();
    CHECK(lw+lh>4,"R108 unexpected CG");
    const unsigned x=c.posX(scan),y=c.posY(scan);
    CHECK((x>>lw)!=unsigned(c.cgPosX()) || (y>>lh)!=unsigned(c.cgPosY()),"R108 CG geometry");
    return ((y&((1u<<lh)-1))<<lw)+(x&((1u<<lw)-1));
  }

  unsigned get(int pos,int level) const
  {
    if (pos<0) return (level>1 || level< -1) ? 2u : 0u;
    CHECK(pos>15 || !slots[pos].done,"R108 later neighbour");
    return slots[pos].next;
  }

  template<class Read>
  unsigned bin(CoeffCodingContext &c, const TCoeff *coeff, const Ctx &ctx,
               unsigned id,int scan,Read read)
  {
    if (c.bdpcm()!=BdpcmMode::NONE) return read();
    static const TsBracketOdds::Mass slope={mass("HHI_R108_UP"),mass("HHI_R108_DOWN")};
    const unsigned idx=find(c,scan);
    Slot &e=slots[idx];
    const unsigned step=1u<<c.log2CGWidth();
    e.left=idx%step ? int(idx)-1 : -1;
    e.top=idx>=step ? int(idx)-int(step) : -1;
    const unsigned pos=c.blockPos(scan);
    // A full coefficient is available only across a group boundary.
    const int l=e.left<0 && c.posX(scan) ? int(coeff[pos-1]) : 0;
    const int t=e.top<0 && c.posY(scan) ? int(coeff[pos-c.width()]) : 0;
    e.prior=std::max(get(e.left,l),get(e.top,t));
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    e.j=TsTemporal::arithmeticRow(id,m.state_est());
    e.q=e.prior==2 && slope.up>slope.down ? TsBracketOdds::project(e.j,slope) : e.j;
    TsWire::trace.offer(28,id,64*e.j+32,64*e.q+32);
    e.gt=read();
    return e.gt;
  }

  void save(CoeffCodingContext &c,int scan,unsigned sig,unsigned par)
  {
    if (c.bdpcm()!=BdpcmMode::NONE) return;
    const unsigned idx=find(c,scan);
    Slot &e=slots[idx];
    CHECK(e.done || scan-c.minSubPos()!=int(processed),"R108 order");
    e.par=par;
    e.pos=idx;
    e.next=!sig ? 0u : !e.gt ? e.prior : (par || !e.prior ? 2u : 1u);
    e.done=true;
    ++processed;
  }

  void beforeInverse(CoeffCodingContext &c,int scan,int last,int value,int predictor,int protect)
  {
    if (c.bdpcm()!=BdpcmMode::NONE || scan>last) return;
    CHECK(predictor!=-1 || protect || value<=0,"R108 requires native rank");
    slots[find(c,scan)].rank=unsigned(value);
  }

  void finish(CoeffCodingContext &c, const TCoeff *coeff)
  {
    for (unsigned i=0;i<processed;++i)
    {
      const int scan=c.minSubPos()+int(i);
      const auto &e=slots[find(c,scan)];
      const unsigned pos=c.blockPos(scan);
      int a,b;
      c.neighTS(a,b,scan,coeff);
      const unsigned x=unsigned(std::abs(int(coeff[pos])));
      const unsigned p=unsigned(std::max(std::abs(a),std::abs(b)));
      const unsigned native=x==0 ? 0 : x==p ? 1 : x+unsigned(x<p);
      CHECK(native!=e.rank || e.gt!=unsigned(native>1) || e.par!=(e.gt ? native%2 : 0),
            "R108 syntax mismatch");
      CHECK((e.next==0 && x>1) || (e.next==2 && x<=1),"R108 invalid bound");
      const int64_t d=TsTemporal::Price::at(e.q,e.gt)-TsTemporal::Price::at(e.j,e.gt);
      std::fprintf(stderr,"R108 %u %u %d %d %u %u %u %u %u %u %u %u %u %u %u %u %lld\n",
          i,e.pos,e.left,e.top,unsigned(std::abs(a)),unsigned(std::abs(b)),x,e.rank,
          e.prior,e.gt,e.par,e.next,e.j,e.q,c.log2CGWidth(),unsigned(c.maxLog2TrDRange()),(long long)d);
    }
  }
};
}
