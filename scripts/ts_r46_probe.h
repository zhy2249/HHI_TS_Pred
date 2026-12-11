#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Contexts.h"
#include "CommonLib/Reshape.h"
#include <array>
#include <cmath>
#include <cstdio>
#include <map>
#include <vector>
#ifdef TS_R55_DONORS
#include "ts_r55_donors.h"
#endif
#ifdef TS_R52_CENSUS
#include "ts_r52_census.h"
#endif
#ifdef TS_R48_WIRE
#include "ts_wire_trace.h"
#endif
#ifdef TS_R48_PAIRED
#include "ts_r48_paired.h"
#endif
#ifdef TS_R47_CONFIDENCE
#include "ts_r47_confidence.h"
#endif
namespace TsR46
{
inline int rounded(int z,int d){return z<0?-((-z+d/2)/d):(z+d/2)/d;}
inline int slope(int64_t v,int64_t n)
{
  int best=0;int64_t value=0;
  for(int k=1;k<=8;++k){int64_t c=k*(int64_t(k)*v-16*n);if(c<value){value=c;best=k;}}
  return best;
}
using Key=std::array<int,6>;
inline Key key(const TransformUnit &tu,CompID c)
{
  const auto a=tu.blocks[c];return {tu.cu->slice->m_poc,int(c),a.x,a.y,int(a.width),int(a.height)};
}
struct Event
{
  BinProbModel_Std native;
  int poc,c,intra,k,ones=0,flags[3]={-1,-1,-1};
  unsigned id,bin;
};
struct Research
{
  static constexpr unsigned span=2*SIGN_PRED_MAX_BUF_SIZE;
  static constexpr unsigned combinations=1<<SIGN_PRED_MAX_NUM;
  std::array<std::array<int,span>,3> border{};
  std::array<std::array<uint32_t,combinations>,3> costs{};
  std::map<Key,std::vector<size_t>> pending;
  std::vector<Event> events;
#ifdef TS_WIRE_R76
  size_t retired=0,peakPending=0;
#endif
  std::array<unsigned,16> samples{};
  void prepare(const TransformUnit &tu,CompID c,const CompArea area,const CPelBuf &reco,const CPelBuf &pred,
               const Pel *native,const std::vector<Pel> *lut)
  {
    const int w=area.width,h=area.height;const bool left=area.x!=0||area.y==0,top=area.y!=0||area.x==0;
    const int first=left?0:h/2,last=top?(w+h)/2:h/2;
    for(int i=first;i<last;++i)for(auto &row:border)row[i]=native[i];
    for(int side=0;side<2;++side)
    {
      const bool horizontal=side==0;
      int available=horizontal?area.x:area.y;
      if(available<4 || tu.cs->sps->m_bitDepths[toChannelType(c)]>12)continue;
      int size=horizontal?h:w;
      ptrdiff_t normal=horizontal?1:reco.stride,along=horizontal?reco.stride:1,pa=horizontal?pred.stride:1;
      int64_t v=0,n=0;
      for(int t=0;t<size;++t)
      {
        const Pel *b=reco.buf+t*along;
        int d1=int(b[-normal])-b[-2*normal],d2=int(b[-2*normal])-b[-3*normal],d3=int(b[-3*normal])-b[-4*normal];
        n+=int64_t(d1)*d2+int64_t(d2)*d3;v+=int64_t(d2)*d2+int64_t(d3)*d3;
      }
      int k=slope(v,n);const unsigned sample=side+2*unsigned(k==0)+4*unsigned(k==8)+8*unsigned(lut!=nullptr);
      const bool record=samples[sample]++<4;
      for(int t=0;t<size;t+=2)
      {
        int j=horizontal?(h/2-1-t/2):(h/2+t/2),a[2],grad[2],prediction[2];
        for(int l=0;l<2;++l)
        {
          const Pel *b=reco.buf+(t+l)*along;
          a[l]=b[-normal];grad[l]=a[l]-b[-2*normal];
          prediction[l]=pred.buf[(t+l)*pa];if(lut)prediction[l]=(*lut)[prediction[l]];
        }
        for(int m=0;m<3;++m)
        {
          int gain=m==0?8:m==1?0:k,s=0;
          for(int l=0;l<2;++l)s+=a[l]+rounded(gain*grad[l],8)-prediction[l];
          border[m][j]=rounded(s,2);
        }
        CHECK(border[0][j]!=native[j],"native border pair differs");
        if(record && t==0)std::fprintf(stderr,"R46_V %lld %lld %d %d %d %d %d %d %d %d %d %d\n",
          (long long)v,(long long)n,k,a[0],grad[0],prediction[0],a[1],grad[1],prediction[1],
          border[0][j],border[1][j],border[2][j]);
      }
    }
  }
  void score(unsigned pattern,unsigned original,int first,int last,const Pel *resi,bool scaled,int16_t scale,Pel maxVal)
  {
    std::array<uint32_t,3> e{};
    for(int j=first;j<last;++j)
    {
      int r=scaled?Reshape::scalePel(resi[j],scale,maxVal):resi[j];
      for(int m=0;m<3;++m)e[m]+=std::abs(border[m][j]-r);
    }
#ifdef TS_R48_PAIRED
    TsR48::observed.score(pattern,first,last,border[0],resi,scaled,scale,maxVal);
#endif
    CHECK(e[0]!=original,"native sign pattern L1 cost differs");
    for(int m=0;m<3;++m)costs[m][pattern]=(e[m]<<SIGN_PRED_MAX_NUM)|pattern;
  }
  template<class Decoder> unsigned read(Decoder &dec,const TransformUnit &tu,CompID c,unsigned id,unsigned k,unsigned count)
  {
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];
    const auto pre=m;
#ifdef TS_R48_WIRE
    TsWire::trace.defer(TsWire::signScope(c==COMP_Y),id,m.state());
#endif
    unsigned bit=dec.decodeBin(id);
    Event ev{};ev.native=pre;ev.poc=tu.cu->slice->m_poc;ev.c=int(c);ev.intra=(tu.cu->predMode==MODE_INTRA);
    ev.k=k;ev.ones=int(count);ev.id=id;ev.bin=bit;
    auto &indices=pending[key(tu,c)];CHECK(indices.size()!=k,"unexpected sign payload order");
    indices.push_back(events.size());events.push_back(ev);
#ifdef TS_WIRE_R76
    peakPending=std::max(peakPending,events.size());
#endif
    return bit;
  }
  template<class Positions,class Costs> void resolve(const TransformUnit &tu,CompID c,const Positions &pos,const uint8_t *flags,const Costs &native)
  {
    if(pos.empty())return;
    const auto loc=key(tu,c);auto it=pending.find(loc);
    CHECK(it==pending.end() || it->second.size()!=pos.size(),"unpaired delayed sign TU");
    for(unsigned j=0;j<native.size();++j)CHECK(native[j]!=costs[0][j],"packed anchor score mismatch");
    unsigned size=1u<<pos.size(),start=0;const auto q=tu.getCoeffs(c);
    for(size_t k=0;k<pos.size();++k)
    {
      const unsigned len=size>>k,mask=len>>1;unsigned real=q.at(pos[k])<0;
      auto &e=events[it->second[k]];
      for(int m=0;m<3;++m){
        const auto begin=costs[m].begin()+start;
        unsigned best=(*std::min_element(begin,begin+len))&(combinations-1);
        e.flags[m]=int(real^unsigned((best&mask)!=0));
      }
#ifdef TS_R47_CONFIDENCE
      TsR47::observed.observe(tu,c,std::abs(int(q.at(pos[k]))),start,len,native,e.native.state(),e.bin,e.native.estFracBits(e.bin));
#endif
#ifdef TS_R48_PAIRED
      TsR48::observed.observe(tu,c,std::abs(int(q.at(pos[k]))),start,len,native,e.native.state(),e.bin,
                              e.native.estFracBits(e.bin),e.id,
#ifdef TS_WIRE_R76
                              retired+
#endif
                              it->second[k]);
#endif
      CHECK(e.flags[0]!=flags[k] || e.bin!=flags[k],"reconstructed true coefficient disagrees with native sign symbol");
      if(real)start+=mask;
    }
#ifdef TS_R52_CENSUS
    TsR52Census::observed.observe(tu,c,pos,it->second,events);
#endif
#ifdef TS_R55_DONORS
    TsR55::observed.note(tu,c,pos,it->second,events);
#endif
    pending.erase(it);
#ifdef TS_WIRE_R76
    if(pending.empty()){retired+=events.size();events.clear();}
#endif
  }
  static bool same(const BinProbModel_Std &a,const BinProbModel_Std &b)
  {
    return a.getState()==b.getState() && a.getStateUsed()==b.getStateUsed() && a.getWinSizes()==b.getWinSizes() &&
      a.getAdaptRateWeight()==b.getAdaptRateWeight() && a.getAdaptRateOffset(0)==b.getAdaptRateOffset(0) &&
      a.getAdaptRateOffset(1)==b.getAdaptRateOffset(1);
  }
  void finish()
  {
    CHECK(!pending.empty(),"unreconstructed sign payloads");
#ifdef TS_WIRE_R76
    CHECK(!events.empty(),"unconsumed CTU sign events");
    std::fprintf(stderr,"R76_SIGNS %zu %zu\n",retired,peakPending);
    return;
#endif
    struct Sum{uint64_t n=0,changed=0,baseOnes=0,altOnes=0,orig=0,fixed=0,adaptive=0,starts=0,resets=0;};
    std::map<std::array<int,5>,Sum> summary;
    std::map<unsigned,std::array<BinProbModel_Std,3>> models;
    int curr=-1;
    for(const auto &e:events)
    {
      CHECK(e.flags[0]<0,"missing sign interpretation");
      if(curr!=e.poc){models.clear();curr=e.poc;}
      auto &m=models[e.id];bool fresh=false,reset=false;
      // Establish actual initial model on first use. Detect native refreshes
      // within the picture by an independently advanced unmodified channel.
      if(!m_seen[e.id] || m_seen[e.id]!=unsigned(e.poc+1)){fresh=true;m_seen[e.id]=e.poc+1;}
      else reset=!same(m[0],e.native);
      if(fresh||reset)for(auto &item:m)item=e.native;
      for(int a=0;a<3;++a){
        int b=e.flags[a];auto &s=summary[{e.poc,e.c,e.intra,int(e.ones>1),a}];
        ++s.n;s.changed+=unsigned(b)!=e.bin;s.baseOnes+=e.bin;s.altOnes+=b;s.starts+=fresh;s.resets+=reset;
        s.orig+=e.native.estFracBits(e.bin);s.fixed+=e.native.estFracBits(b);s.adaptive+=m[a].estFracBits(b);
        m[a].update(b);
      }
    }
    for(const auto &it:summary){
      const auto &k=it.first;const auto &v=it.second;
      std::fprintf(stderr,"R46_P %d %d %d %d %d %llu %llu %llu %llu %llu %llu %llu %llu %llu\n",
        k[0],k[1],k[2],k[3],k[4],(unsigned long long)v.n,(unsigned long long)v.changed,(unsigned long long)v.baseOnes,
        (unsigned long long)v.altOnes,(unsigned long long)v.orig,(unsigned long long)v.fixed,(unsigned long long)v.adaptive,
        (unsigned long long)v.starts,(unsigned long long)v.resets);
    }
  }
  ~Research() noexcept
  {
    try { finish(); } catch(const std::exception &e) { std::fprintf(stderr,"%s\n",e.what());std::abort(); }
  }
  std::map<unsigned,unsigned> m_seen;
};
inline thread_local Research observed;
}
