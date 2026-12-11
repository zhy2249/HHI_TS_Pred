#pragma once
#include "DecoderLib/tsaudit/Replay.h"
#include <array>
#include <memory>
namespace TsR49
{
using TsAudit::Snapshot;
inline thread_local std::unique_ptr<Snapshot> pending;
inline TsAudit::Native *begin(const TransformUnit &tu,CompID c,const Ctx &ctx)
{
  if(tu.cu->getBdpcmMode(c)!=BdpcmMode::NONE || tu.cs->sps->getMaxLog2TrDynamicRange(toChannelType(c))!=15)return nullptr;
  CHECK(pending || tu.cs->sps->m_tsIntervalRank || TsFixedPrediction::mode()!=1,"R49 requires Current");
  pending=std::make_unique<Snapshot>();auto &s=*pending;
  TsAudit::captureIdentity(s,tu,c);s.budget=(tu.blocks[c].area()*7)>>2;
  s.rice=1+(tu.cs->sps->m_spsRangeExtension.m_tsrcRicePresentFlag?tu.cu->slice->m_tsrcIndex:0);
  s.entry=TsAudit::saveContext(ctx);return &s.native;
}
struct Site { std::array<int,5> n; };
inline std::pair<int,int> nominate(int l,int u,int d,int ll,int uu)
{
  if(l && l==u)return {l==d?0:1,l};
  bool h=l && l==ll,v=u && u==uu;
  if(h==v)return {4,0};
  return h?std::pair<int,int>{u?3:2,l}:std::pair<int,int>{l?3:2,u};
}
inline int transpose(int value,int p){return value==0?p:(value==p?0:value);}
inline TsAudit::Replay replay(const Snapshot &s,const TransformUnit &tu,CompID comp,const std::vector<TCoeff> &q,bool state)
{
  CoeffCodingContext c(tu,comp,false,tu.cu->getBdpcmMode(comp));
  TsAudit::Sink sink(s.entry);int budget=s.budget;
  for(int g=0;g<int(s.g.groupSig.size());++g)
  {
    c.initSubblock(g,s.g.groupSig[g]);
    auto path=TsFixedPrediction::replayRateCG(c,q.data(),
        [&](int i){return TsFixedPrediction::ratePredictor(c,i,q.data());},budget,s.rice,sink);
    sink.result.paths.push_back({path.pass1,path.pass2,budget});
  }
  TsAudit::Replay out;out.bins=std::move(sink.result);
  if(state)for(auto &m:sink.ctx)out.exit.emplace_back(m);
  return out;
}
struct Counts {uint64_t tus=0,changedTU=0,positions=0,swapped=0,zero=0,hit=0,opportunities=0,base=0,test=0,cuts=0;};
struct Data
{
  std::map<std::array<int,3>,Counts> summary;
  std::array<unsigned,64> seen{};
  ~Data(){for(const auto &kv:summary){auto &k=kv.first;auto &v=kv.second;
    std::fprintf(stderr,"R49_P %d %d %d %llu %llu %llu %llu %llu %llu %llu %llu %llu %llu\n",k[0],k[1],k[2],
      (unsigned long long)v.tus,(unsigned long long)v.changedTU,(unsigned long long)v.positions,(unsigned long long)v.swapped,
      (unsigned long long)v.zero,(unsigned long long)v.hit,(unsigned long long)v.opportunities,
      (unsigned long long)v.base,(unsigned long long)v.test,(unsigned long long)v.cuts);}}
};
inline thread_local Data data;
inline void end(const TransformUnit &tu,CompID comp,const Ctx &ctx)
{
  if(!pending)return;
  auto s=std::move(pending);TsAudit::captureGeometry(*s,tu,comp);s->exit=TsAudit::saveContext(ctx);
  const auto control=replay(*s,tu,comp,s->q,true);TsAudit::validateNative(*s,control);
  const auto &g=s->g;const int n=g.scan.size(),group=1<<g.logCG;
  std::vector<int> rank(n);
  for(int i=0;i<n;++i)rank[g.scan[i]]=i;
  std::vector<Site> inputs(n);
  for(int i=0;i<n;++i){
    int x=g.scan[i]%g.w,y=g.scan[i]/g.w;
    auto past=[&](int dx,int dy){
      if(x<dx || y<dy)return -1;
      int pos=(y-dy)*g.w+x-dx,idx=rank[pos];
      return idx/group==i/group && idx<i?pos:-1;};
    inputs[i].n={past(1,0),past(0,1),past(1,1),past(2,0),past(0,2)};
  }
  for(int mask=0;mask<16;++mask){
    std::vector<TCoeff> mapped(n),decoded(n);
    auto &v=data.summary[{s->poc,int(comp),mask}];++v.tus;v.positions+=n;v.base+=control.bins.bits;
    int changed=0;
    for(int i=0;i<n;++i)
    {
      auto pick=[&](const std::vector<TCoeff> &q){std::array<int,5> a{};
        for(int k=0;k<5;++k){int pos=inputs[i].n[k];if(pos>=0)a[k]=q[pos];}
        return nominate(a[0],a[1],a[2],a[3],a[4]);};
      int pos=g.scan[i],q=s->q[pos];auto [category,p]=pick(s->q);
      bool use=category<4 && (mask&(1<<category));
      if(use){++v.opportunities;v.zero+=q==0;v.hit+=q==p;}
      mapped[pos]=transpose(q,use?p:0);changed+=mapped[pos]!=q;
      auto [dc,dp]=pick(decoded);
      decoded[pos]=transpose(mapped[pos],dc<4 && (mask&(1<<dc))?dp:0);
      CHECK(decoded[pos]!=q || dc!=category || dp!=p,"noncausal support inverse");
    }
    v.swapped+=changed;v.changedTU+=bool(changed);
    for(int a=0;a<n;a+=group)
    {
      int firstA=group,firstB=group;
      for(int i=group-1;i>=0;--i){int pos=g.scan[a+i];if(s->q[pos])firstA=i;if(mapped[pos])firstB=i;}
      CHECK(firstA!=firstB,"support transform changed the first nonzero in a group");
      unsigned k=unsigned(mask)+16*unsigned(firstA==group)+32*unsigned(changed!=0);
      if(data.seen[k]++<2){
        std::fprintf(stderr,"R49_V %d %d",g.w,mask);
        for(int i=a;i<a+group;++i){int pos=g.scan[i];std::fprintf(stderr," %d %d %d",pos,int(s->q[pos]),int(mapped[pos]));}
        std::fputc('\n',stderr);
      }
    }
    if(!changed){v.test+=control.bins.bits;continue;}
    const auto other=replay(*s,tu,comp,mapped,false);v.test+=other.bins.bits;
    for(size_t i=0;i<control.bins.paths.size();++i){
      const auto x=control.bins.paths[i],y=other.bins.paths[i];v.cuts+=x.p1!=y.p1 || x.p2!=y.p2 || x.end!=y.end;}
  }
}
}
