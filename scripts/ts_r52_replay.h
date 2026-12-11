#pragma once
#include "ts_r41_filter.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsTerminalSign.h"
#include <map>
namespace TsR52Replay
{
using Key=std::array<int,6>;
struct Edit { int from=0,to=0,hidden=0;uint64_t hash=0;std::vector<std::pair<int,int>> changes; };
struct Plane { int width=0,height=0;std::vector<uint8_t> seen;std::vector<Pel> base,delta;int64_t preDelta=0;unsigned tus=0; };
struct Replay
{
  std::map<Key,Edit> edits;unsigned expected=0,used=0;bool busy=false;
  const TransformUnit *owner=nullptr;int component=-1,poc=-1;
  std::array<Plane,3> planes{};
  std::vector<Pel> alternate;
#ifdef TS_R58_TARGET
  std::ifstream filteredFile;
  std::vector<int16_t> filteredPlane;
#endif
  Replay()
  {
    if(!TsR41Filter::selection())return;
    const char *path=std::getenv("HHI_R52_EDITS");CHECK(!path,"missing sparse terminal edits");
#ifdef TS_R58_TARGET
    const char *fpath=std::getenv("HHI_R58_FILTERED_ORG");CHECK(!fpath,"missing verified preprocessed source");
    filteredFile.open(fpath,std::ios::binary);CHECK(!filteredFile,"cannot read filter target");
#endif
    std::ifstream in(path);Key k;
    while(in>>k[0]>>k[1]>>k[2]>>k[3]>>k[4]>>k[5]){
      Edit e;unsigned n;in>>e.from>>e.to>>e.hidden>>e.hash>>n;
      CHECK(!in || !n || edits.count(k),"bad or duplicate sparse edit");
      for(unsigned i=0;i<n;++i){int p,q;in>>p>>q;CHECK(!in || p<0 || p>=k[4]*k[5],"invalid raster edit");e.changes.emplace_back(p,q);}
      edits.emplace(k,std::move(e));++expected;
    }
  }
  void frame(Picture &p)
  {
    if(poc==p.m_poc)return;
    poc=p.m_poc;
#ifdef TS_R58_TARGET
    if(TsR41Filter::selection()){
      const auto y=p.getRecoBuf().Y();size_t n=size_t(y.width)*y.height;std::vector<unsigned char> bytes(2*n);
      filteredFile.seekg(std::streamoff(2*n*poc));filteredFile.read(reinterpret_cast<char*>(bytes.data()),bytes.size());CHECK(!filteredFile,"truncated linear target");
      filteredPlane.resize(n);for(size_t j=0;j<n;++j)filteredPlane[j]=int16_t(unsigned(bytes[2*j])+(unsigned(bytes[2*j+1])<<8));
    }
#endif
    for(unsigned c=0;c<3;++c){
      const auto a=p.getRecoBuf().get(CompID(c));Plane &v=planes[c];v.width=a.width;v.height=a.height;
      v.seen.assign(v.width*v.height,0);v.base.resize(v.seen.size());v.delta.resize(v.seen.size());v.preDelta=0;v.tus=0;
    }
  }
  template<class Native> void inverse(TransformUnit &tu,CompID c,TCoeff *scratch,Native run)
  {
    if(busy || !TsR41Filter::selection())return;
    const auto &a=tu.blocks[c];Key k={tu.cu->slice->m_poc,int(c),a.x,a.y,int(a.width),int(a.height)};auto it=edits.find(k);
    if(it==edits.end())return;
    CHECK(owner || tu.jointCbCr,"overlapping adjusted transform");frame(*tu.cs->picture);
    const Edit &info=it->second;const unsigned size=a.area();auto q=tu.getCoeffs(c);
    CoeffCodingContext g(tu,c,false,tu.cu->getBdpcmMode(c));int oldLast=tu.lastPos[c],newLast=-1;
    uint64_t signature=14695981039346656037ULL;
    for(int i=0;i<=oldLast;++i)signature=TsTerminalSign::mix(signature,q.buf[g.blockPos(i)]);
    CHECK(signature!=info.hash,"committed DQ source hash differs at inverse");
    std::vector<TCoeff> orig(q.buf,q.buf+size),saved(scratch,scratch+size);
    for(const auto &e:info.changes){CHECK(q.buf[e.first]==e.second,"ineffective sparse edit");q.buf[e.first]=e.second;}
    for(int i=0;i<tu.getTbAreaAfterCoefZeroOut(c);++i)if(q.buf[g.blockPos(i)])newLast=i;
    int state=0,mode=tu.cu->slice->m_depQuantEnabledIdc;
    for(int i=newLast;i>=0;--i){int level=std::abs(int(q.buf[g.blockPos(i)]));state=(g_stateTransTab[mode]>>(8*state+4*(level&1)))&15;}
#ifdef TS_R55_PAIR
    CHECK(info.from!=info.to || state!=info.from || newLast!=oldLast || info.changes.size()!=2,"state-neutral exchange mismatch");
    const int step=mode==1?2:4,lim=std::min(oldLast-1,(1<<g.log2CGSize())-1);
    int lo=-1,hi=-1;unsigned oa=0,ob=0;
    for(int i=1;i<=lim;++i){
      const int r=g.blockPos(i);if(q.buf[r]!=orig[r]){if(lo<0)lo=i;else hi=i;}
      if((i/step)&1){oa^=std::abs(int(orig[r]))&1;ob^=std::abs(int(q.buf[r]))&1;}
    }
    CHECK(lo<1 || hi!=lo+step || oa==ob || q.buf[g.blockPos(lo)]!=orig[g.blockPos(hi)] ||
          q.buf[g.blockPos(hi)]!=orig[g.blockPos(lo)] || std::abs(int(orig[g.blockPos(lo)]-orig[g.blockPos(hi)]))!=1,
          "wrong donor alphabet or syndrome");
#else
    CHECK((newLast<0 && info.to>=0) || (newLast>=0 && state!=info.to) ||
          bool(info.hidden)!=(newLast>0 && q.buf[0]!=0) ||
          (info.hidden && TsTerminalSign::signBit(mode,state)!=unsigned(q.buf[0]<0)),"alternative terminal is not representable");
#endif
    tu.lastPos[c]=newLast;alternate.assign(size,0);PelBuf output(alternate.data(),a.width,a.height);
    busy=true;if(newLast>=0)run(output);busy=false;
    std::copy(orig.begin(),orig.end(),q.buf);std::copy(saved.begin(),saved.end(),scratch);tu.lastPos[c]=oldLast;
    owner=&tu;component=int(c);++used;edits.erase(it);
  }
  void rescale(const TransformUnit &tu,CompID c,int scale,const ClpRng &range)
  {
    if(owner!=&tu || component!=int(c))return;
    const auto a=tu.blocks[c];PelBuf r(alternate.data(),a.width,a.height);r.scaleSignal(scale,0,range);
  }
  template<class Lut> void reconstructed(const TransformUnit &tu,CompID c,const CPelBuf &pred,const CPelBuf &res,
                                         const ClpRng &range,const Lut &lut)
  {
    if(owner!=&tu || component!=int(c))return;
    auto &pl=planes[c];const auto a=tu.blocks[c];const bool reshape=c==COMP_Y && tu.cu->slice->m_lmcsEnabledFlag;
#ifdef TS_R58_TARGET
    int64_t targetDiff=0,moment=0,noise=0,energy=0;
#endif
    const auto *org=TsR13DecodeObservation::originalFrame(*tu.cs->picture);CHECK(!org,"missing native source");
#ifdef TS_R54_COLLECT
    const int64_t saved=pl.preDelta;
#endif
    for(unsigned y=0;y<a.height;++y)for(unsigned x=0;x<a.width;++x){
      if(a.x+int(x)>=pl.width || a.y+int(y)>=pl.height)continue;
      const int i=(a.y+y)*pl.width+a.x+x,basePred=pred.at(x,y);
      int cur=std::clamp(basePred+int(res.at(x,y)),range.min,range.max);
      int alt=std::clamp(basePred+int(alternate[y*a.width+x]),range.min,range.max);
      if(reshape){cur=lut[cur];alt=lut[alt];}
      CHECK(pl.seen[i],"overlapping terminal geometry");pl.seen[i]=1;pl.base[i]=cur;pl.delta[i]=alt-cur;
      const int64_t e=cur-org->plane[c][i],d=alt-cur;pl.preDelta+=d*(2*e+d);
#ifdef TS_R58_TARGET
      if(c==COMP_Y){
        const int64_t raw=org->plane[c][i],fv=filteredPlane[i],ef=cur-fv;
        targetDiff+=d*(2*ef+d);moment+=2*d*(raw-fv);noise+=(raw-fv)*(raw-fv);energy+=d*d;
      }
#endif
    }
#ifdef TS_R54_COLLECT
    std::fprintf(stderr,"R54_D %d %d %d %d %u %u %lld\n",poc,int(c),a.x,a.y,a.width,a.height,(long long)(pl.preDelta-saved));
#endif
#ifdef TS_R58_TARGET
    if(c==COMP_Y){
      CHECK(targetDiff-(pl.preDelta-saved)!=moment,"actual temporal-source identity mismatch");
      std::fprintf(stderr,"R58_D %d %d %d %d %u %u %lld %lld %lld %lld %lld\n",poc,int(c),a.x,a.y,a.width,a.height,
        (long long)(pl.preDelta-saved),(long long)targetDiff,(long long)moment,(long long)energy,(long long)noise);
    }
#endif
    ++pl.tus;owner=nullptr;
  }
  void before(Picture &p)
  {
    frame(p);TsR41Filter::preHash=TsR41Filter::signature(p);
    if(!TsR41Filter::selection())return;
#ifdef TS_R55_PAIR
    CHECK(owner,"unconsumed local exchange");
#else
    CHECK(owner || TsR41Filter::preHash!=TsR41Filter::control().at(unsigned(p.m_poc)).pre,"history not restored before alt injection");
#endif
    for(int c=0;c<3;++c){
      const auto &pl=planes[c];auto buf=p.getRecoBuf().get(CompID(c));uint64_t changed=0;
      for(int y=0;y<pl.height;++y)for(int x=0;x<pl.width;++x){
        const int i=y*pl.width+x;if(!pl.seen[i])continue;
        CHECK(buf.at(x,y)!=pl.base[i],"actual prefilter reconstruction differs");
#ifndef TS_R55_PAIR
        buf.at(x,y)+=pl.delta[i];
#endif
        changed+=pl.delta[i]!=0;
      }
      std::fprintf(stderr,"R52_PRE %d %d %u %llu %lld\n",p.m_poc,c,pl.tus,(unsigned long long)changed,(long long)pl.preDelta);
    }
  }
  ~Replay(){if(TsR41Filter::selection()){std::fprintf(stderr,"R52_USED %u %u %zu\n",expected,used,edits.size());}}
};
inline thread_local Replay probe;
}
