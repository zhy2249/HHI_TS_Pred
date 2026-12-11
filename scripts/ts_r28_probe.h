#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsNonemptySupport.h"
#include "CommonLib/TsLastMagnitude.h"
#include <cinttypes>
#include <map>

namespace TsR28
{
struct Template
{
  unsigned n=0,nz=0,excess=0,saturated=0;
  std::array<unsigned,5> raw{};
};
inline Template read(CoeffCodingContext &g,const TCoeff *q,int scan)
{
  Template t;
  const auto add=[&](int pos)
  {
    const unsigned a=std::abs(int(q[pos])),v=std::min(8u+(a&1),a);
    t.raw.at(t.n++)=a;t.nz+=v!=0;t.excess+=v-(v!=0);t.saturated+=v>=8;
  };
  if(g.nstIdx())
  {for(int j=scan+1;j<=std::min(scan+5,g.scanPosLast());++j)add(g.blockPos(j));}
  else
  {
    const int w=g.width(),h=g.height(),x=g.posX(scan),y=g.posY(scan),pos=g.blockPos(scan);
    if(x+1<w){add(pos+1);if(x+2<w)add(pos+2);if(y+1<h)add(pos+w+1);}
    if(y+1<h){add(pos+w);if(y+2<h)add(pos+2*w);}
  }
  return t;
}
struct Tally { uint64_t n=0,ones=0,changed=0,a=0,c=0,m=0,pa=0; };
struct Research
{
  TsLastMagnitude::PartitionModel<6> model[2];
  int poc=-1,comp=0,dq=0;
  std::map<std::array<int,4>,Tally> rows;
  std::map<std::array<unsigned,4>,std::array<unsigned,2>> hist;
  std::array<unsigned,24> samples{};
  void reset(){for(auto &x:model)x.reset();}
  void flush()
  {
    for(const auto &it:rows)
    {
      const auto &k=it.first;const auto &v=it.second;
      std::fprintf(stderr,"R28_C %d %d %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
        " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",poc,k[0],k[1],k[2],k[3],v.n,v.ones,v.changed,v.a,v.c,v.m,v.pa);
    }
    rows.clear();
  }
  void begin(const TransformUnit &tu,CompID c)
  {
    if(poc!=tu.cu->slice->m_poc){flush();poc=tu.cu->slice->m_poc;}
    comp=int(c);dq=tu.cu->slice->m_depQuantEnabledIdc;
  }
  TsLastMagnitude::Trial enter(int kind,unsigned id,const Ctx &ctx,const Template &t)
  {
    auto v=model[kind].enter(ctx,id,t.nz);
    if(v.parent!=v.mixed)TsWire::trace.offer(4u<<kind,id,v.parent,v.mixed);
    return v;
  }
  void accept(int kind,const TsLastMagnitude::Trial &t,unsigned bit,const Template &s)
  {
    const auto after=model[kind].accept(t,bit);const auto coarse=kind ? std::min(unsigned(NGTXCTX-1),s.excess)
                                :std::min(unsigned(NSIGCTX-1),(s.nz+s.excess+1)>>1);
    ++hist[{unsigned(kind),coarse,s.nz,t.parent>>6}][bit];
    auto &v=rows[{comp,dq,kind,int(s.nz)}];++v.n;v.ones+=bit;v.changed+=t.parent!=t.mixed;
    v.pa+=TsLastMagnitude::unit(t.parent);v.a+=TsNonemptySupport::Distribution::price(t.parent,bit);
    v.c+=TsNonemptySupport::Distribution::price(t.child,bit);v.m+=TsNonemptySupport::Distribution::price(t.mixed,bit);
    const unsigned key=kind+2*s.nz+12*int(t.mixed!=t.parent);
    if(samples[key]>=8)return;
    ++samples[key];
    std::fprintf(stderr,"R28_V %d %u %u %u %u %u %u %u %u %u %u %u %u",kind,s.n,s.nz,s.excess,
       s.saturated,coarse,t.before,t.parent,t.child,t.mixed,bit,after,unsigned(NGTXCTX));
    for(unsigned i=0;i<s.n;++i)std::fprintf(stderr," %u",s.raw[i]);
    std::fputc('\n',stderr);
  }
  ~Research()
  {
    flush();
    for(const auto &it:hist)
    {
      const auto &k=it.first;
      std::fprintf(stderr,"R28_H %u %u %u %u %u %u\n",k[0],k[1],k[2],k[3],it.second[0],it.second[1]);
    }
  }
};
inline thread_local Research observed;
}
