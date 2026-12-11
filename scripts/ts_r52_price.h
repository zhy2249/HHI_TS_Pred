#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsTerminalSign.h"
#include "DecoderLib/tsaudit/BinTrace.h"
#include "EncoderLib/CABACWriter.h"
#include <array>
#include <fstream>
#include <map>
#include <memory>

namespace TsR52Price
{
using Key=std::array<int,6>;
inline Key key(const TransformUnit &tu,CompID c){const auto &a=tu.blocks[c];return {tu.cu->slice->m_poc,int(c),a.x,a.y,int(a.width),int(a.height)};}
struct Entry
{
  struct Stage{std::unique_ptr<Ctx> ctx;int base=0;TsAudit::Native actual;};
  std::array<Stage,3> stage;
  std::vector<std::pair<int,int>> edits;
  int target=-2;
  uint64_t signature=0;
};
struct Work
{
  std::map<Key,Entry> data;
  unsigned expected=0,used=0;
  Work()
  {
    const char *path=std::getenv("HHI_R52_EDITS");CHECK(!path,"missing native terminal edits");std::ifstream f(path);
    Key k;
    while(f>>k[0]>>k[1]>>k[2]>>k[3]>>k[4]>>k[5]){
      int from,to,hidden;unsigned n;uint64_t s;f>>from>>to>>hidden>>s>>n;CHECK(!f || !n || data.count(k),"bad edit");
      auto &e=data[k];e.target=to;e.signature=s;
      for(unsigned i=0;i<n;++i){int p,q;f>>p>>q;CHECK(!f,"truncated edit");e.edits.emplace_back(p,q);}++expected;
    }
  }
  struct Capture
  {
    TsAudit::Native *&sink;TsAudit::Native *saved;bool active=false;
    Capture(Work &w,const TransformUnit &tu,CompID c,int phase,const Ctx &current,TsAudit::Native *&s):sink(s),saved(s)
    {
      const Key id=key(tu,c);auto it=w.data.find(id);
      if(it==w.data.end()){
#ifdef TS_R55_PAIR
        return;
#endif
        if(phase!=2 || tu.jointCbCr || tu.cu->slice->m_depQuantEnabledIdc==0 || tu.cu->slice->m_signDataHidingEnabledFlag ||
           tu.lastPos[c]<=0 || !TU::getDelayedSignCoding(tu,c) || !tu.getCoeffs(c).at(0,0))return;
        it=w.data.emplace(id,Entry{}).first;
      }
      auto &p=it->second.stage[phase];CHECK(p.ctx || saved,"overlapping syntax span");
      p.ctx=std::make_unique<Ctx>(current);p.base=current.getBaseLevel();sink=&p.actual;active=true;
    }
    ~Capture(){if(active)sink=saved;}
  };
  template<class FlagBuilder> void score(TransformUnit &tu,CompID c,TCoeff *temp,FlagBuilder makeFlags)
  {
    const auto id=key(tu,c);const auto it=data.find(id);if(it==data.end())return;auto &e=it->second;
    CHECK(!e.stage[2].ctx,"missing native sign entry");const bool altered=!e.edits.empty();
    auto q=tu.getCoeffs(c);const int n=q.width*q.height,oldLast=tu.lastPos[c];CoeffCodingContext geom(tu,c,false,tu.cu->getBdpcmMode(c));
    auto &count=tu.numPredAreaSigns[c];const unsigned cnt=count;uint8_t *flags=tu.getSignsPredArea(c);
    std::vector<TCoeff> before(q.buf,q.buf+n),workspace(temp,temp+n);const int flagSize=TU::getSignPredArea(tu,c).area();
    std::vector<uint8_t> oldFlags(flags,flags+flagSize);
    static thread_local BitEstimator_Std est;
    CABACWriter wr(est,nullptr);
    auto calc=[&](unsigned phase,bool omit){
      auto &p=e.stage[phase];CHECK(!p.ctx,"missing selected ordinary syntax state");est.getCtx()=*p.ctx;
      est.getCtx().setBaseLevel(p.base);est.resetBits();est.countWithUpdate(true);
      if(tu.lastPos[c]<0)return uint64_t(0);
      if(phase==0)wr.residual_coding_last(tu,c,nullptr);
      else if(phase==1)wr.residual_coding_coef(tu,c,nullptr);
      else{
        unsigned all=tu.numPredAreaSigns[c]&65535u,nPred=std::min<unsigned>(all,tu.maxNumPredSigns(c)),gt=std::min<unsigned>(nPred,tu.numPredAreaSigns[c]>>16);
        unsigned rank=all;const int dc=std::abs(int(q.at(0,0)));
        if(omit && dc && tu.lastPos[c]>0){
          rank=0;auto area=TU::getSignPredArea(tu,c);for(unsigned y=0;y<area.height;++y)for(unsigned x=0;x<area.width;++x)
            rank+=(x||y) && std::abs(int(q.at(x,y)))>=dc;
        }
        const auto &set=Ctx::SignPredFlag[to_underlying(toChannelType(c))];const unsigned base=CU::isIntra(*tu.cu)?0:2;
        for(unsigned k=0;k<all;++k){if(k==rank)continue;if(k<nPred)est.encodeBin(flags[k],set(base+int(k<gt)));else est.encodeBinEP(flags[k]);}
      }
      return est.getEstFracBits();
    };
    std::array<int64_t,3> base{},other{};
    for(int k=altered?0:2;k<3;++k){
      base[k]=calc(k,false);
      CHECK(uint64_t(base[k])!=e.stage[k].actual.bits,"native anchor span did not reproduce its actual coefficient price");
    }
#ifdef TS_R54_COLLECT
    auto signInfo=[&](){
      int gate=0,neg=0,state=0,sum=0,exception=0;
      const int dq=tu.cu->slice->m_depQuantEnabledIdc;
      for(int i=tu.lastPos[c];i>=0;--i){
        int a=std::abs(int(q.buf[geom.blockPos(i)]));sum+=a;state=(g_stateTransTab[dq]>>(8*state+4*(a&1)))&15;
      }
      if(tu.lastPos[c]>0 && q.at(0,0)){
        neg=q.at(0,0)<0;exception=TsTerminalSign::signBit(dq,state)^unsigned(neg);
#ifdef TS_R55_PAIR
        unsigned sy=0;const int step=dq==1?2:4,lim=std::min(tu.lastPos[c]-1,(1<<geom.log2CGSize())-1);
        for(int i=1;i<=lim;++i)if((i/step)&1)sy^=std::abs(int(q.buf[geom.blockPos(i)]))&1;
        exception=sy^unsigned(neg);
#endif
        int rank=0,dc=std::abs(int(q.at(0,0)));auto region=TU::getSignPredArea(tu,c);
        for(unsigned y=0;y<region.height;++y)for(unsigned x=0;x<region.width;++x)
          rank+=(x||y) && std::abs(int(q.at(x,y)))>=dc;
        gate=1+(rank>=tu.maxNumPredSigns(c));
      }
      return std::array<int,4>{gate,exception,state,sum};
    };
    const auto anchorInfo=signInfo();const int64_t originalOmitted=calc(2,true);
#endif
    int newLast=oldLast;
    if(altered){
      ++used;uint64_t h=14695981039346656037ULL;
      for(int i=0;i<=oldLast;++i)h=TsTerminalSign::mix(h,q.buf[geom.blockPos(i)]);
      CHECK(h!=e.signature,"q hash mismatch before alternative rate replay");
      for(const auto &change:e.edits)q.buf[change.first]=change.second;
      newLast=-1;for(int i=0;i<tu.getTbAreaAfterCoefZeroOut(c);++i)if(q.buf[geom.blockPos(i)])newLast=i;
      tu.lastPos[c]=newLast;
      if(newLast>=0)makeFlags();else count=0;
    }
    for(int k=altered?0:2;k<3;++k)other[k]=calc(k,true);
#ifdef TS_R54_COLLECT
    const auto altInfo=signInfo();const int64_t altFull=calc(2,false);
    const bool preserveMts=c!=COMP_Y || !CU::isIntra(*tu.cu) || !TU::isMTSAllowed(tu,COMP_Y) ||
      ((anchorInfo[3]>MTS_TH_COEFF[0])==(altInfo[3]>MTS_TH_COEFF[0]) &&
       (anchorInfo[3]>MTS_TH_COEFF[1])==(altInfo[3]>MTS_TH_COEFF[1]));
    const bool legal=altered && oldLast==newLast && newLast>=0 && preserveMts;
#ifdef TS_R55_PAIR
    CHECK(!legal || anchorInfo[0]!=altInfo[0] || anchorInfo[0]==0 || anchorInfo[1]==altInfo[1] ||
          anchorInfo[2]!=altInfo[2] || anchorInfo[3]!=altInfo[3],"paired syntax invariants failed");
#endif
    std::fprintf(stderr,"R54_R %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %lld %lld %lld %lld\n",
      id[0],id[1],id[2],id[3],id[4],id[5],tu.cu->slice->m_depQuantEnabledIdc,int(CU::isIntra(*tu.cu)),
      int(altered),int(legal),anchorInfo[0],anchorInfo[1],altInfo[0],altInfo[1],oldLast,
      (long long)(originalOmitted-base[2]),(long long)(other[0]+other[1]+altFull-base[0]-base[1]-base[2]),
      (long long)(other[0]+other[1]+other[2]-base[0]-base[1]-base[2]),(long long)base[2]);
#endif
    const bool transMayChange=newLast<=0 && (isMTS(tu.mtsIdx[c]) || isNST(tu.mtsIdx[c]));
    const int cls=!altered?0:newLast<0?3:transMayChange?4:newLast!=oldLast?2:1;
    auto &v=totals[{id[0],int(c),cls}];++v[0];
    for(int i=0;i<3;++i){v[1+i]+=base[i];v[4+i]+=other[i];}
    std::copy(before.begin(),before.end(),q.buf);std::copy(workspace.begin(),workspace.end(),temp);
    std::copy(oldFlags.begin(),oldFlags.end(),flags);tu.lastPos[c]=oldLast;count=cnt;data.erase(it);
  }
  std::map<std::array<int,3>,std::array<int64_t,7>> totals;
  ~Work(){
    for(const auto &x:totals){std::fprintf(stderr,"R52_RATE %d %d %d",x.first[0],x.first[1],x.first[2]);for(auto v:x.second)std::fprintf(stderr," %lld",(long long)v);std::fputc('\n',stderr);}
    std::fprintf(stderr,"R52_RATE_USED %u %u %zu\n",expected,used,data.size());
  }
};
inline thread_local Work corpus;
}
