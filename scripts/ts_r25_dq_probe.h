#pragma once
#include "CommonLib/TsNonemptySupport.h"
#include <cmath>
#include <cinttypes>
#include <map>

namespace TsR25
{
using TsNonemptySupport::Distribution;
inline unsigned replacement(unsigned p,unsigned alpha,bool center)
{
  const unsigned q=Distribution::unit(p);
  const unsigned t=center?TsNonemptySupport::oddsCenters[alpha>>6]:Distribution::unit(alpha);
  const unsigned e=((32768-q)*(32768-t))>>15;
  const unsigned z=32768-e;
  const unsigned r=std::min(32767u,(q*32768+z/2)/z);
  return (r>>6)==(p>>6)?p:r;
}
struct Counters
{
  uint64_t groups=0,hits=0,ends=0,aliases=0,verified=0,price[3]{};
  double expected[3]{};
};
struct State
{
  int poc=-1,comp=0,dq=0;
  bool switched=false;
  std::map<std::array<int,3>,Counters> rows;
  std::array<unsigned,16> samples{};
  void flush()
  {
    for(const auto &r:rows)
    {
      const auto &k=r.first;const auto &v=r.second;
      std::fprintf(stderr,"R25_C %d %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
        " %" PRIu64 " %" PRIu64 " %" PRIu64 " %.15g %.15g %.15g\n",poc,k[0],k[1],k[2],
        v.groups,v.hits,v.ends,v.aliases,v.verified,v.price[0],v.price[1],v.price[2],v.expected[0],v.expected[1],v.expected[2]);
    }
    rows.clear();
  }
  void begin(const TransformUnit &tu,CompID c)
  {
    if(poc!=tu.cu->slice->m_poc){flush();poc=tu.cu->slice->m_poc;}
    comp=int(c);dq=tu.cu->slice->m_depQuantEnabledIdc;
    switched=CoeffCodingContext::getSwitchCondition(*tu.cu,toChannelType(c));
  }
  Counters &cell(const CoeffCodingContext &g){return rows[{comp,dq,int(g.nstIdx()!=0)}];}
  ~State(){flush();}
};
inline thread_local State observed;

inline std::array<unsigned,5> neighbours(CoeffCodingContext &g,const TCoeff *q,int s)
{
  std::array<unsigned,5> a{};int n=0;
  if(g.nstIdx())
  {
    for(int j=s+1;j<=std::min(s+5,g.scanPosLast());++j){a[n++]=std::abs(int(q[g.blockPos(j)]));}
  }
  else
  {
    const int x=g.posX(s),y=g.posY(s),w=g.width(),h=g.height(),pos=g.blockPos(s);
    if(x+1<w)
    {
      a[n++]=std::abs(int(q[pos+1]));
      if(x+2<w)a[n++]=std::abs(int(q[pos+2]));
      if(y+1<h)a[n++]=std::abs(int(q[pos+w+1]));
    }
    if(y+1<h)
    {
      a[n++]=std::abs(int(q[pos+w]));
      if(y+2<h)a[n++]=std::abs(int(q[pos+2*w]));
    }
  }
  return a;
}

struct Trial
{
  int scan=0,state=0,next=0;
  unsigned id=0,lastId=0,p=0,alpha=0,full=0,center=0;
  bool pending=false;
  BinProbModel_Std terminalEntry;
  void prepare(CoeffCodingContext &g,const TCoeff *q,int s,int dqState,uint64_t tab,
               unsigned nativeId,const Ctx &ctx)
  {
    CHECK(q[g.blockPos(s)]!=0 || tab!=g_stateTransTab[observed.dq],"Invalid decoder zero counterfactual");
    scan=s;state=dqState;next=int((tab>>(8*state))&15);id=nativeId;
    lastId=g.sigCtxIdAbs(s-1,q,next);
    CHECK(g.sigCtxIdAbs(s,q,state)!=id,"Did not restore actual greater-X template");
    const auto &store=static_cast<const CtxStore<BinProbModel_Std>&>(ctx);
    p=store[id].state();terminalEntry=store[lastId];
    auto virtualModel=terminalEntry;
    if(lastId==id)virtualModel.update(0);
    alpha=virtualModel.state();full=replacement(p,alpha,false);center=replacement(p,alpha,true);
  }
  void finish(CoeffCodingContext &g,const TCoeff *q,bool bit)
  {
    auto &v=observed.cell(g);
    ++v.hits;v.ends+=!bit;v.aliases+=id==lastId;pending=!bit;
    const unsigned candidates[]={p,full,center};
    for(unsigned i=0;i<3;++i)
    {v.price[i]+=Distribution::price(candidates[i],bit);v.expected[i]+=1.-double(Distribution::unit(candidates[i]))/32768.;}
    const int kind=int(bit)+2*int(id==lastId)+4*int(g.nstIdx()!=0)+8*int(observed.comp!=0);
    if(observed.samples[kind]>=12)return;
    ++observed.samples[kind];
    const auto ch=toChannelType(CompID(observed.comp));
    const auto *sets=g.nstIdx()?Ctx::SigFlagNST:observed.switched?Ctx::SigFlagCtxSetSwitch:Ctx::SigFlag;
    std::fprintf(stderr,"R25_V %d %d %d %d %d %d %d %u %u %u %u %u %u %d",int(isLuma(ch)),observed.dq,state,next,
        int(g.posX(scan)+g.posY(scan)),int(g.posX(scan-1)+g.posY(scan-1)),int(g.nstIdx()!=0),id,lastId,p,alpha,full,center,int(bit));
    constexpr int groupOffsets[]={0,2,0,4}; // native CoeffCodingContext initialization, states 0 and 2 share.
    for(int offset:groupOffsets)std::fprintf(stderr," %u",sets[to_underlying(ch)+offset](0));
    for(int i:{scan,scan-1})for(auto x:neighbours(g,q,i))std::fprintf(stderr," %u",x);
    const auto stored=terminalEntry.getState(),used=terminalEntry.getStateUsed();
    std::fprintf(stderr," %u %u %u %u %u %u %u %u\n",stored.first,stored.second,used.first,used.second,
         terminalEntry.getWinSizes(),terminalEntry.getAdaptRateWeight(),terminalEntry.getAdaptRateOffset(0),terminalEntry.getAdaptRateOffset(1));
  }
  void verify(CoeffCodingContext &g,int s,int st,const TCoeff *q,const Ctx &ctx)
  {
    if(!pending)return;
    const unsigned live=g.sigCtxIdAbs(s,q,st);
    CHECK(s!=scan-1 || st!=next || live!=lastId ||
          static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[live].state()!=alpha,"Failed reached virtual DQ terminal");
    ++observed.cell(g).verified;pending=false;
  }
};
} // namespace TsR25
