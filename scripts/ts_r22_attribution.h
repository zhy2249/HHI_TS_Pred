// Private fixed-q attribution on complete retrained Current TUs. Do not use in production.
#pragma once
#include "DecoderLib/tsaudit/Replay.h"
#include "CommonLib/TsIntervalRank.h"
#include <cinttypes>
#include <memory>

namespace TsR22
{
using TsAudit::Snapshot;
using TsAudit::Path;

enum Family { Group, Significance, Sign, GreaterOne, Parity, GreaterEven, Remainder, BypassSign, FamilyCount };
constexpr int cellCount = FamilyCount * 15; // five neighbourhoods, three rank directions
struct Cell { std::array<int64_t,6> price{}; };
struct Site { int raw, current, candidate, support, direction; };

inline std::vector<Site> sites(const Snapshot &s)
{
  std::vector<Site> out;
  for (int pos : s.g.scan)
  {
    const int l=pos%s.g.w ? std::abs(int(s.q[pos-1])) : 0;
    const int u=pos>=s.g.w ? std::abs(int(s.q[pos-s.g.w])) : 0;
    const int a=std::abs(int(s.q[pos]));
    const int current=TsFixedPrediction::remap(a,std::max(l,u));
    const int candidate=TsIntervalRank::encode(l,u,a);
    const int support=std::max(l,u)<=1 ? 0 : std::min(l,u)<=1 ? 1 : l==u ? 2 : 3;
    out.push_back({a,current,candidate,support,(candidate>current)-(candidate<current)});
  }
  return out;
}

inline int rank(const Site &x, bool candidate) { return candidate ? x.candidate : x.current; }

inline std::vector<Path> plan(const Snapshot &s,const std::vector<Site> &x,bool candidate)
{
  std::vector<Path> out;
  int budget=s.budget;
  auto g=s.g;
  for(g.cg=0;g.cg<int(g.groupSig.size());++g.cg)
  {
    int p1=-1,p2=-1;
    if(g.isSigGroup())
    {
      bool seen=false;
      for(int i=g.minSubPos();i<=g.maxSubPos() && budget>=4;++i)
      {
        const int a=rank(x[i],candidate);
        budget-=int(seen || i!=g.maxSubPos());
        if (a) { budget-=2+(a>1); seen=true; }
        p1=i;
      }
      for(int i=g.minSubPos();i<=g.maxSubPos() && budget>=4;++i)
      { budget-=std::min(4,rank(x[i],candidate)/2); p2=i; }
    }
    out.push_back({p1,p2,budget});
  }
  return out;
}

struct Coverage
{
  int64_t tus=0, groups=0, significant=0, singleton=0, first=0, hitCurrent=0, hitCandidate=0;
  int64_t lowCheaper=0, lowDearer=0, highCheaper=0, highDearer=0, changedCut=0;
};
struct Totals
{
  std::array<Cell,cellCount> cells{};
  Coverage coverage{};
};
struct Picture
{
  int poc=-1;
  std::array<Totals,3> part{};
  void flush()
  {
    for(int c=0;c<3;++c)
    {
      const auto &v=part[c].coverage;
      if(!v.tus) { continue; }
      std::fprintf(stderr,"R22_N %d %d %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64
          " %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 "\n",
          poc,c,v.tus,v.groups,v.significant,v.singleton,v.first,v.hitCurrent,v.hitCandidate,
          v.lowCheaper,v.lowDearer,v.highCheaper,v.highDearer,v.changedCut);
      for(int k=0;k<cellCount;++k)
      {
        const auto &p=part[c].cells[k].price;
        if (!std::any_of(p.begin(),p.end(),[](int64_t n){return n!=0;})) { continue; }
        std::fprintf(stderr,"R22_C %d %d %d %d %d",poc,c,k/15,(k%15)/3,k%3-1);
        for(auto v:p) { std::fprintf(stderr," %" PRId64,v); }
        std::fputc('\n',stderr);
      }
    }
    part={};
  }
  ~Picture() { flush(); }
};
inline thread_local Picture picture;
inline thread_local std::unique_ptr<Snapshot> pending;

inline TsAudit::Native *begin(const TransformUnit &tu,CompID comp,const Ctx &ctx)
{
  if(tu.cu->getBdpcmMode(comp)!=BdpcmMode::NONE || tu.cs->sps->getMaxLog2TrDynamicRange(toChannelType(comp))!=15)
    { return nullptr; }
  CHECK(pending || tu.cs->sps->m_tsIntervalRank || TsFixedPrediction::mode()!=1,"R22 expects a fresh Current TU");
  pending=std::make_unique<Snapshot>();
  auto &s=*pending;
  TsAudit::captureIdentity(s,tu,comp);
  s.budget=(tu.blocks[comp].area()*7)>>2;
  s.rice=1+(tu.cs->sps->m_spsRangeExtension.m_tsrcRicePresentFlag?tu.cu->slice->m_tsrcIndex:0);
  s.entry=TsAudit::saveContext(ctx);
  return &s.native;
}

inline void price(const Snapshot &s,const std::vector<Site> &x,const std::vector<Path> &path,
                  bool candidate,int cell,Totals &out,std::vector<int64_t> &frozenSite)
{
  auto g=s.g;
  TsAudit::Sink sink(s.entry);
  const int actualCol=cell==0?4:cell==3?5:-1;
  const auto credit=[&](Family family,int site,int64_t frozen,int64_t dynamic)
  {
    const int group=site<0?4:x[site].support;
    const int dir=site<0?0:x[site].direction;
    auto &p=out.cells[int(family)*15+group*3+dir+1].price;
    p[cell]+=frozen;
    if(actualCol>=0) { p[actualCol]+=dynamic; }
    if(site>=0) { frozenSite[site]+=frozen; }
  };
  const auto bin=[&](Family family,int site,unsigned b,unsigned id)
  {
    sink.encodeBin(b,id);
    credit(family,site,s.entry.at(id).v[8+b],sink.result.events.back().cost);
  };
  for(g.cg=0;g.cg<int(g.groupSig.size());++g.cg)
  {
    const int first=g.minSubPos(),last=g.maxSubPos();
    const auto &p=path[g.cg];
    if(!g.isLastSubSet() || !g.only1stSigGroup()) { bin(Group,-1,g.isSigGroup(),g.sigGroupCtxId(true)); }
    if(!g.isSigGroup()) { continue; }
    bool seen=false;
    for(int i=first;i<=p.p1;++i)
    {
      const auto &v=x[i];
      if(seen || i!=last) { bin(Significance,i,v.raw!=0,g.sig[i]); }
      if(v.raw)
      {
        seen=true;
        const int a=rank(v,candidate);
        bin(Sign,i,s.q[g.scan[i]]<0,g.sign[i]);
        bin(GreaterOne,i,a>1,g.gt1[i]);
        if(a>1) { bin(Parity,i,a&1,g.parity); }
      }
    }
    for(int i=first;i<=p.p2;++i)
    {
      const int a=rank(x[i],candidate);
      for(int j=0;j<4 && a>=2+2*j;++j) { bin(GreaterEven,i,a>=4+2*j,g.gt[j]); }
    }
    for(int i=first;i<=last;++i)
    {
      const int cut=i<=p.p2?10:i<=p.p1?2:0;
      const int a=cut?rank(x[i],candidate):x[i].raw;
      if(a<cut) { continue; }
      const auto before=sink.result.bits;
      sink.encodeRemAbsEP(cut?(a-cut)/2:a,s.rice,COEF_REMAIN_BIN_REDUCTION,g.range);
      const auto cost=sink.result.bits-before;
      credit(Remainder,i,cost,cost);
      if(!cut && a) { sink.encodeBinEP(s.q[g.scan[i]]<0); credit(BypassSign,i,1<<SCALE_BITS,1<<SCALE_BITS); }
    }
  }
  if(cell==0)
  {
    TsAudit::Replay control;
    control.bins=std::move(sink.result);
    control.bins.paths=path;
    for(const auto &m:sink.ctx) { control.exit.emplace_back(m); }
    TsAudit::validateNative(s,control);
  }
}

inline void end(const TransformUnit &tu,CompID comp,const Ctx &ctx)
{
  if(!pending) { return; }
  auto &s=*pending;
  TsAudit::captureGeometry(s,tu,comp);
  s.exit=TsAudit::saveContext(ctx);
  if(picture.poc!=s.poc) { picture.flush(); picture.poc=s.poc; }
  auto &out=picture.part[int(comp)];
  auto &v=out.coverage;
  ++v.tus;
  const auto x=sites(s);
  const auto a=plan(s,x,false),b=plan(s,x,true);
  std::vector<int64_t> aa(x.size()),ba(x.size()),ab(x.size()),bb(x.size());
  price(s,x,a,false,0,out,aa);
  price(s,x,a,true,1,out,ba);
  price(s,x,b,false,2,out,ab);
  price(s,x,b,true,3,out,bb);
  for(int g=0;g<int(a.size());++g)
  {
    ++v.groups;
    if(!s.g.groupSig[g]) { continue; }
    ++v.significant;
    const int first=g<<s.g.logCG,stop=(g+1)<<s.g.logCG;
    int nz=0;
    for(int i=first;i<stop;++i)
    {
      nz+=x[i].raw!=0;
      const int cutA=i<=a[g].p2?10:i<=a[g].p1?2:0;
      const int cutB=i<=b[g].p2?10:i<=b[g].p1?2:0;
      v.changedCut+=cutA!=cutB;
      if(!cutA || !x[i].raw) { continue; }
      ++v.first;
      v.hitCurrent+=x[i].current==1; v.hitCandidate+=x[i].candidate==1;
      v.lowCheaper+=x[i].direction<0 && ba[i]<aa[i]; v.lowDearer+=x[i].direction<0 && ba[i]>aa[i];
      v.highCheaper+=x[i].direction>0 && ba[i]<aa[i]; v.highDearer+=x[i].direction>0 && ba[i]>aa[i];
    }
    v.singleton+=nz==1;
  }
  pending.reset();
}
} // namespace TsR22
