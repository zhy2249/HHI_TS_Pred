#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/Picture.h"
#include "CommonLib/TsR13DecodeObservation.h"
#include "CommonLib/UnitTools.h"
#include <array>
#include <cinttypes>
#include <vector>

namespace TsR39
{
constexpr std::array<int,4> strengths={-2,-1,1,2};
inline int rounded(int x){return x<0?-((-x+8)/16):(x+8)/16;}
inline int level(int z,int q,int k,int lo,int hi)
{
  if(std::abs(q)!=1)return z;
  const int m=std::abs(z),v=m+rounded(k*m);return std::clamp(z<0?-v:v,lo,hi);
}
struct Pending
{
  const TransformUnit *request=nullptr,*ready=nullptr;
  int cls=0;
  std::vector<Pel> base;
  std::array<std::vector<Pel>,4> alternatives;
};
struct Totals
{
  uint64_t tus=0,nonzero=0,first=0,pixels=0,preSse=0,postSse=0;
  std::array<uint64_t,4> changed{};
  std::array<int64_t,4> pre{},post{};
};
struct Frame
{
  int poc=-1,w=0,h=0;
  std::vector<int8_t> tags;
  std::vector<Pel> pre;
  std::array<std::vector<Pel>,4> delta;
  std::array<Totals,4> tab{};
  void init(const Picture &p)
  {
    if(poc==p.m_poc)return;
    poc=p.m_poc;auto y=p.getRecoBuf().Y();w=y.width;h=y.height;
    tags.assign(w*h,-1);pre.resize(w*h);for(auto &v:delta)v.resize(w*h);tab={};
  }
};
inline thread_local Pending pending;
inline thread_local Frame frame;
inline thread_local std::array<unsigned,48> counts{};
inline void begin(const TransformUnit &tu,CompID c)
{
  CHECK(pending.ready,"Actual luma inverse has no matching reconstruction");
  pending.request=c==COMP_Y?&tu:nullptr;
}
template<class Inverse> void trial(const TransformUnit &tu,CompID comp,const CoeffBuf &original,const PelBuf &resi,Inverse inv)
{
  if(comp!=COMP_Y || pending.request!=&tu)return;
  pending.request=nullptr;
  if(tu.cu->getBdpcmMode(comp)!=BdpcmMode::NONE || TU::getNstIdx(tu,comp) || tu.cs->sps->getMaxLog2TrDynamicRange(ChannelType::LUMA)!=15)return;
  const auto q=tu.getCoeffs(comp);const int w=q.width,h=q.height,n=w*h;
  int nz=0,n1=0;
  for(int y=0;y<h;++y)for(int x=0;x<w;++x){const int v=q.at(x,y);nz+=v!=0;n1+=std::abs(v)==1;}
  if(!n1)return;
#ifdef TS_R41_PHASE
  if(!tu.cu->slice->m_depQuantEnabledIdc || tu.mtsIdx[comp]==MtsType::SKIP)return;
  TsR41::state.verify(tu);
#endif
  frame.init(*tu.cs->picture);
  const int cls=2*int(tu.mtsIdx[comp]==MtsType::SKIP)+int(nz>1);
  pending.ready=&tu;pending.cls=cls;pending.base.resize(n);
  auto &stats=frame.tab[cls];++stats.tus;stats.nonzero+=nz;stats.first+=n1;
  std::vector<TCoeff> zp(n);
  for(int y=0;y<h;++y)for(int x=0;x<w;++x)pending.base[y*w+x]=resi.at(x,y);
  for(int ki=-1;ki<4;++ki)
  {
    const int k=ki<0?0:strengths[ki];
    for(int y=0;y<h;++y)for(int x=0;x<w;++x)
    {
      const int z=original.at(x,y),v=q.at(x,y);int effective=k;
#ifdef TS_R41_PHASE
      const int e=TsR41::state.phase[y*w+x];
#ifdef TS_R41_REPLAY_FILTER
      const int policy=TsR41Filter::phase();
#else
      constexpr int policy=TS_R41_PHASE;
#endif
      effective=policy==0?(e==0?k:0):policy==1?(e==1?k:0):(e==1?k:-k);
#endif
      const int out=level(z,v,effective,-32768,32767);zp[y*w+x]=out;
      const int slot=cls*5+ki+1;
      if(counts[slot]<6 && std::abs(v)==1)
      {++counts[slot];std::fprintf(stderr,"R39_Z %d %d %d %d\n",z,v,effective,out);}
    }
    std::vector<Pel> &dst=ki<0?pending.alternatives[0]:pending.alternatives[ki];dst.resize(n);
    PelBuf out(dst.data(),w,h);CoeffBuf in(zp.data(),w,h);inv(in,out);
    if(ki<0)CHECK(dst!=pending.base,"Zero perturbation did not reproduce the native inverse transform");
  }
}
template<class Lut> void consume(const TransformUnit &tu,CompID c,const CPelBuf &pred,const CPelBuf &res,const ClpRng &rng,const Lut &lut)
{
  if(c!=COMP_Y || !pending.ready)return;
  CHECK(pending.ready!=&tu,"Mismatched luma reconstruction owner");
  const Picture &picture=*tu.cs->picture;const auto *orig=TsR13DecodeObservation::originalFrame(picture);
  CHECK(!orig,"Missing actual source");
  const auto &a=tu.blocks[c];const bool reshape=tu.cu->slice->m_lmcsEnabledFlag;
  const auto lin=[&](int q){return reshape?int(lut[q]):q;};
  auto &stats=frame.tab[pending.cls];
  for(int y=0;y<int(a.height);++y)for(int x=0;x<int(a.width);++x)
  {
    if(a.x+x>=frame.w || a.y+y>=frame.h)continue;
    const int i=y*a.width+x,j=(a.y+y)*frame.w+a.x+x;
    CHECK(frame.tags[j]>=0 || res.at(x,y)!=pending.base[i],"Overlapping geometry or residual update");
    const int p=pred.at(x,y),base=std::clamp(p+int(res.at(x,y)),rng.min,rng.max),z=lin(base),o=orig->plane[0][j];
    frame.pre[j]=Pel(z);frame.tags[j]=int8_t(pending.cls);++stats.pixels;
    const int64_t e=z-o;stats.preSse+=e*e;
    for(int k=0;k<4;++k)
    {
      const int v=pending.alternatives[k][i],coded=std::clamp(p+v,rng.min,rng.max),val=lin(coded);
      const int delta=val-z;frame.delta[k][j]=Pel(delta);
      stats.changed[k]+=delta!=0;stats.pre[k]+=2*e*delta+int64_t(delta)*delta;
      const int slot=20+4*pending.cls+k;
      if(counts[slot]<5 && delta)
      {
        ++counts[slot];std::fprintf(stderr,"R39_V %d %d %d %d %d %d %d %d %d %d %" PRId64 "\n",
          p,int(res.at(x,y)),v,rng.min,rng.max,base,coded,z,val,o,2*e*delta+int64_t(delta)*delta);
      }
    }
  }
  pending.ready=nullptr;
}
inline void verifyPre(Picture &p)
{
  frame.init(p);CHECK(pending.ready,"Unconsumed inverse perturbation");
  const auto y=p.getRecoBuf().Y();uint64_t seen=0,mismatch=0;
  for(int row=0;row<frame.h;++row)for(int x=0;x<frame.w;++x){int i=row*frame.w+x;if(frame.tags[i]>=0){++seen;mismatch+=frame.pre[i]!=y.at(x,row);}}
  std::fprintf(stderr,"R39_B %d %" PRIu64 " %" PRIu64 "\n",frame.poc,seen,mismatch);
  CHECK(mismatch,"Counterfactual zero-input pipeline does not reproduce the real before-DBF picture");
#ifdef TS_R41_REPLAY_FILTER
  TsR41Filter::before(p,frame);
#endif
}
inline void finish(Picture &p)
{
#ifdef TS_R41_REPLAY_FILTER
  TsR41Filter::finish(p);
  if(TsR41Filter::selection())return;
#endif
  const auto *orig=TsR13DecodeObservation::originalFrame(p);CHECK(!orig,"Missing original");
  const auto y=p.getRecoBuf().Y();const int lo=p.m_cs->slice->m_lumaPelMin,hi=p.m_cs->slice->m_lumaPelMax;
  uint64_t all=0;
  for(int row=0;row<frame.h;++row)for(int x=0;x<frame.w;++x)
  {
    const int i=row*frame.w+x,c=frame.tags[i],v=y.at(x,row),o=orig->plane[0][i];const int64_t er=v-o;
    all+=er*er;if(c<0)continue;auto &s=frame.tab[c];s.postSse+=er*er;
    for(int k=0;k<4;++k){int d=std::clamp(v+int(frame.delta[k][i]),lo,hi)-v;s.post[k]+=2*er*d+int64_t(d)*d;}
  }
  std::fprintf(stderr,"R39_F %d %" PRIu64 "\n",frame.poc,all);
  for(int c=0;c<4;++c)
  {
    const auto &s=frame.tab[c];
    for(int i=0;i<4;++i)std::fprintf(stderr,"R39_C %d %d %d %" PRIu64 " %" PRIu64 " %" PRIu64
       " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRId64 " %" PRId64 "\n",frame.poc,c,strengths[i],
       s.tus,s.nonzero,s.first,s.pixels,s.changed[i],s.preSse,s.postSse,s.pre[i],s.post[i]);
  }
}
}
