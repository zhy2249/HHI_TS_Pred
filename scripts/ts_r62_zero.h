#pragma once
#include "ts_r61_reference.h"
#ifdef TS_R74_AUDIT
#include "ts_r74_words.h"
#endif
#ifdef TS_R68
#include "ts_r68_online.h"
#endif
#ifdef TS_R67
#include "ts_r67_area.h"
#endif
#ifdef TS_R65
#include "CommonLib/TsTemporalEvidence.h"
#endif
#ifdef TS_R64
#include "ts_r64_skip.h"
#endif
#ifdef TS_R63
#include "CommonLib/TsLastMagnitude.h"
#endif
namespace TsR62
{
constexpr unsigned unavailable=5;
#ifdef TS_WIRE_R76
constexpr int reportPictures=1;
inline int reportPicture(int){return 0;}
#else
constexpr int reportPictures=96;
inline int reportPicture(int poc){return poc;}
#endif
inline unsigned band(unsigned k,unsigned n)
{
  return k==0?0:k==n?4:2*k<n?1:2*k==n?2:3;
}
struct Research : private ProbModelTables
{
  using Pair=std::array<uint64_t,2>;
  using Triple=std::array<uint64_t,3>;
  std::array<std::array<std::array<std::array<Pair,512>,6>,5>,2> hist{};
  std::array<std::array<std::array<Triple,6>,5>,reportPictures> actual{};
  std::array<std::array<Triple,5>,reportPictures> independent{};
  std::array<std::vector<unsigned>,4> prefix;
  std::array<unsigned,25> sampled{};
  std::array<std::array<int,5>,5> shifts{};
  int prepared=-1;
  unsigned stride=0,height=0;
  bool pending=false;
#ifdef TS_R63
  std::array<std::array<unsigned,6>,5> weights{};
  std::array<std::array<unsigned,5>,5> mixtureSamples{};
  using CostTotals=std::array<int64_t,7>;
  std::array<std::array<std::array<CostTotals,5>,5>,reportPictures> mixed{};
#ifdef TS_R65
  std::array<std::array<int64_t,5>,5> evidence{};
  using Diagnostics=std::array<int64_t,7>;
  std::array<std::array<std::array<Diagnostics,5>,5>,reportPictures> logStats{};
  std::array<std::array<unsigned,5>,5> evidenceSamples{};
#endif
  int weightPicture=-1;
  void nextPicture()
  {
    const auto &ctx=TsR61::observed;
    if(ctx.poc==weightPicture)return;
    if(weightPicture<0 || !ctx.available || ctx.poc!=weightPicture+1){
      for(auto &w:weights)w.fill(TsLastMagnitude::weights/2);
#ifdef TS_R65
      evidence={};std::fprintf(stderr,"R65_RESET %d\n",ctx.poc);
#ifdef TS_R68
      TsR68::observed.reset();
#endif
#endif
    }
    weightPicture=ctx.poc;
  }
#endif
#ifdef TS_R62_ACTIVE
  unsigned offered=0;
  void split(const BinProbModel_Std &model,unsigned range,unsigned &mps,uint32_t &lps) const
  {
    if(!pending || offered==model.state())return;
    BinProbModel_Std alt;alt.setAdaptRateWeight(18);alt.setStateUsed({uint16_t(offered),uint16_t(offered)});
    mps=alt.mps();lps=alt.getLPS(range);
  }
#endif
  Research()
  {
#if (defined(TS_R62_WIRE) || defined(TS_R62_FROZEN)) && !defined(TS_R67_WIRE)
    const auto file=std::getenv("HHI_R62_TABLE");CHECK(!file,"missing temporal zero table");
    std::ifstream in(file);int tail;
    for(auto &f:shifts)for(int &s:f){CHECK(!(in>>s)||std::abs(s)>255,"invalid temporal zero table");}
    CHECK(in>>tail,"trailing temporal zero table");
#endif
  }
  static int physical(unsigned id)
  {
    static const auto map=[](){
      std::vector<int> result(ContextSetCfg::NumberOfContexts,-1);
      auto add=[&](CtxSet s,int f){for(unsigned i=s.Offset;i<s.Offset+s.Size;++i){CHECK(result.at(i)!=-1,"gate context collision");result[i]=f;}};
      add(Ctx::SkipFlag,0);add(Ctx::QtRootCbf,1);
      for(int c=0;c<3;++c)add(Ctx::QtCbf[c],2+c);
      return result;
    }();
    return map.at(id);
  }
  unsigned rawSite(int c,unsigned pos) const
  {
    const auto &g=TsR61::observed.grids;
    return c<3?g[c].past[pos]!=0:(g[0].past[pos] || g[1].past[pos] || g[2].past[pos]);
  }
  void prepare()
  {
    auto &base=TsR61::observed;
    if(prepared==base.poc)return;
    prepared=base.poc;
    const auto &g=base.grids;stride=g[0].stride;height=TsR61::ceilSite(g[0].height,g[0].step);
    for(int c=0;c<3;++c)
      CHECK(g[c].stride!=stride || g[c].past.size()!=stride*height,"unregistered temporal occupancy format");
    for(int c=0;c<4;++c){
      auto &p=prefix[c];p.assign((stride+1)*(height+1),0);
      for(unsigned y=0;y<height;++y){
        unsigned count=0;
        for(unsigned x=0;x<stride;++x){count+=rawSite(c,y*stride+x);p[(y+1)*(stride+1)+x+1]=p[y*(stride+1)+x+1]+count;}
      }
    }
  }
  void native(unsigned id,const BinProbModel_Std &m,unsigned bit)
  {
    const int f=physical(id);if(f<0)return;
    int poc=TsR61::observed.poc;CHECK(!pending || poc<0 || reportPicture(poc)>=reportPictures,"unattributed native gate");
    auto &q=independent.at(reportPicture(poc))[f];++q[0];q[1]+=bit;q[2]+=m.estFracBits(bit);
  }
  template<class Decoder> unsigned read(Decoder &decoder,const CompArea &a,unsigned id,int f)
  {
    const auto &base=TsR61::observed;CHECK(f!=physical(id) || pending,"wrong native support id");
    const auto &g=base.grids[a.compID];const int plane=f<2?3:int(a.compID);
    const unsigned x=TsR61::ceilSite(std::min(unsigned(a.x),g.width),g.step),y=TsR61::ceilSite(std::min(unsigned(a.y),g.height),g.step);
    const unsigned X=TsR61::ceilSite(std::min(unsigned(a.x)+a.width,g.width),g.step),Y=TsR61::ceilSite(std::min(unsigned(a.y)+a.height,g.height),g.step);
    unsigned n=(X-x)*(Y-y),k=0,kind=unavailable,A=0,B=0,C=0,D=0;
    if(base.available && n){
      prepare();
      const auto &p=prefix[plane];const unsigned s=stride+1;
      A=p.at(Y*s+X);B=p.at(y*s+x);C=p.at(Y*s+x);D=p.at(y*s+X);k=A+B-C-D;
      CHECK(k>n,"invalid prior rectangle sum");kind=band(k,n);
#ifdef TS_R74_AUDIT
      if(f<2)TsR74::audit.query(f,x,y,X,Y,k);
#endif
#ifndef TS_R62_WIRE
      unsigned brute=0;for(unsigned j=y;j<Y;++j)for(unsigned i=x;i<X;++i)brute+=rawSite(plane,j*stride+i);
      CHECK(k!=brute,"different reference support counts");
#endif
    }
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(decoder.getCtx())[id];unsigned raw=m.state();
    unsigned p0=m.estFracBits(0),p1=m.estFracBits(1);
#ifdef TS_R64
    unsigned priorSkip=0,skipClass=0;
    if(f==0 && kind<5){priorSkip=TsR64::observed.measure(x,y,X,Y);skipClass=band(priorSkip,n);}
#endif
#ifdef TS_R62_ACTIVE
    int h=kind<5?TsR61::zeroFrozen[f][kind]:0;
#else
    int h=kind<5?shifts[f][kind]:0;
#endif
#ifdef TS_R64_ACTIVE
    if(kind<5 && f==0)h=TsR61::skipFrozen[kind][skipClass];
#elif defined(TS_R64_WIRE)
    if(kind<5 && f==0)h=TsR64::observed.offsets[kind][skipClass];
#endif
#ifdef TS_R67_ACTIVE
    h=n?TsR61::areaFrozen[base.areaModel][f][TsR67::Research::group(n)][kind]:0;
#elif defined(TS_R67_WIRE)
    h=n?TsR67::observed.table[f][TsR67::Research::group(n)][kind]:0;
#endif
    unsigned q=TsR61::partition(raw,h);
#ifdef TS_R63
    nextPicture();
    const unsigned child=q,priorShared=weights[f][5],priorLocal=kind<5?weights[f][kind]:priorShared;
    const unsigned shared=TsLastMagnitude::forecast(priorShared,raw,child);
    const unsigned local=TsLastMagnitude::forecast(priorLocal,raw,child);
    q=local;
#ifdef TS_R65
    const int64_t evidenceBefore=kind<5?evidence[f][kind]:0;
    const unsigned logWeight=TsTemporalEvidence::weight(evidenceBefore);
    const unsigned logProb=TsLastMagnitude::forecast(logWeight,raw,child);
    q=logProb;
#endif
#endif
#ifdef TS_R68
    TsR68::Online::Trial online;
    if(f==0 && n){online=TsR68::observed.before(raw,q,kind,n);q=64*online.output+32;if((q>>6)==(raw>>6))q=raw;}
#endif
#ifdef TS_R62_ACTIVE
    if(!(base.activeMask&(f==0?2u:1u)))q=raw;
    offered=q;
#endif
#ifdef TS_R62_WIRE
#ifdef TS_WIRE_R66
    if(q!=raw)TsWire::trace.offer(16,id,raw,q);
#else
    if(q!=raw)TsWire::trace.offer(f==0?8:4,id,raw,q);
#endif
#endif
#ifdef TS_R74_STATE
    auto checkModel=m;const auto oldWeight=m.getAdaptRateWeight();
    const uint16_t midpoint=uint16_t(64*(q>>6)+32);
    checkModel.setAdaptRateWeight(18);checkModel.setStateUsed({midpoint,midpoint});
    CHECK(checkModel.state_est()!=(q>>6) || checkModel.mps()!=(q>>14),"wrong actually installed gate interval");
#endif
    pending=true;const unsigned bit=decoder.decodeBin(id);pending=false;
#ifdef TS_R74_STATE
    checkModel.update(bit);checkModel.setAdaptRateWeight(oldWeight);
    CHECK(checkModel.getState()!=m.getState() || checkModel.getStateUsed()!=m.getStateUsed() ||
          checkModel.state()!=m.state() || checkModel.getAdaptRateWeight()!=m.getAdaptRateWeight() ||
          checkModel.getAdaptRateOffset(false)!=m.getAdaptRateOffset(false) || checkModel.getAdaptRateOffset(true)!=m.getAdaptRateOffset(true),
          "gate changed the next native CABAC model");
    TsR74::audit.checked(f,raw,q);
#endif
#ifdef TS_R68
    if(f==0 && n)TsR68::observed.after(online,base.poc,bit);
#endif
#ifdef TS_R67
    TsR67::observed.record(base.poc,f,n,k,kind,raw,bit);
#endif
#ifdef TS_R64
    if(f==0){
      if(kind<5)TsR64::observed.event(n,k,priorSkip,kind,skipClass,raw,bit);
      if(bit)TsR64::observed.commit(x,y,X,Y);
    }
#endif
#ifdef TS_R63
    if(kind<5){
      if((child>>6)!=(raw>>6)){
        weights[f][5]=TsLastMagnitude::posterior(priorShared,raw,child,bit);
        weights[f][kind]=TsLastMagnitude::posterior(priorLocal,raw,child,bit);
      }
      auto price=[&](unsigned p){return int64_t(ProbModelTables::m_binFracBits[p>>6].intBits[bit]);};
#ifdef TS_R65
      auto &e=evidence[f][kind];e=TsTemporalEvidence::advance(e,price(raw)-price(child));
      auto &info=logStats.at(reportPicture(base.poc))[f][kind];++info[0];info[1]+=price(raw);info[2]+=price(child);
      info[3]+=price(local);info[4]+=price(logProb);info[5]=e;info[6]+=unsigned(priorLocal==1 || priorLocal+1==TsLastMagnitude::weights);
      if(evidenceSamples[f][kind]++<6)
        std::fprintf(stderr,"R65_V %lld %u %d %u %u %u %lld %lld %lld\n",(long long)evidenceBefore,raw,h,child,logWeight,logProb,
                     (long long)price(raw),(long long)price(child),(long long)e);
#endif
      auto &x=mixed.at(reportPicture(base.poc))[f][kind];++x[0];x[1]+=bit;x[2]+=price(raw);x[3]+=price(child);
      x[4]+=price(shared);x[5]+=price(local);x[6]+=local!=raw;
      if(mixtureSamples[f][kind]++<3)
        std::fprintf(stderr,"R63_V %u %d %u %u %u %u %u %u %u %u\n",raw,h,child,bit,priorShared,priorLocal,shared,local,weights[f][5],weights[f][kind]);
    }
#endif
    auto &v=actual.at(reportPicture(base.poc))[f][kind];++v[0];v[1]+=bit;v[2]+=bit?p1:p0;
    ++hist[base.poc!=0][f][kind][raw>>6][bit];
    if(kind<5 && sampled[5*f+kind]++<3)
      std::fprintf(stderr,"R62_V %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",x,y,X,Y,k,n,kind,raw,q,bit,A,B,C,D);
    return bit;
  }
  ~Research()
  {
#ifdef TS_R63
#ifdef TS_R65
    for(int i=0;i<reportPictures;++i)for(int f=0;f<5;++f)for(int k=0;k<5;++k){
      const auto &x=logStats[i][f][k];if(x[0]){std::fprintf(stderr,"R65_P %d %d %d",i,f,k);
        for(auto v:x)std::fprintf(stderr," %lld",(long long)v);
        std::fputc('\n',stderr);}
    }
#endif
    for(int i=0;i<reportPictures;++i)for(int f=0;f<5;++f)for(int k=0;k<5;++k){
      const auto &x=mixed[i][f][k];if(x[0]){
        std::fprintf(stderr,"R63_P %d %d %d",i,f,k);
        for(auto v:x)std::fprintf(stderr," %lld",(long long)v);
        std::fputc('\n',stderr);
      }
    }
#endif
    for(int i=0;i<reportPictures;++i)for(int f=0;f<5;++f){
      Triple total{};for(int k=0;k<6;++k){auto &v=actual[i][f][k];
        for(unsigned j=0;j<3;++j)total[j]+=v[j];
        if(v[0])std::fprintf(stderr,"R62_P %d %d %d %llu %llu %llu\n",i,f,k,(unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2]);
      }
      if(total!=independent[i][f]){std::fprintf(stderr,"wrong native zero gate census at %d %d\n",i,f);std::abort();}
    }
#ifndef TS_R62_WIRE
    for(int i=0;i<2;++i)for(int f=0;f<5;++f)for(int k=0;k<6;++k)for(int j=0;j<512;++j){
      const auto &v=hist[i][f][k][j];if(v[0]+v[1])std::fprintf(stderr,"R62_H %d %d %d %d %llu %llu\n",i,f,k,j,(unsigned long long)v[0],(unsigned long long)v[1]);
    }
#endif
  }
};
inline thread_local Research observed;
}
